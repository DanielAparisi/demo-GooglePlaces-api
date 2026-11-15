import json
import random

import pytest
import requests

import script
from comun import leads_csv


class FakeResp:
    def __init__(self, data, status_code=200):
        self._data = data
        self.status_code = status_code

    def json(self):
        return self._data


@pytest.fixture
def places(monkeypatch):
    """Simula Text Search (New): `paginas` mapea pageToken (None = primera) → respuesta."""
    paginas = {}
    llamadas = []

    def fake_post(url, json, headers, timeout):
        assert headers['X-Goog-FieldMask'] == script.CAMPOS
        llamadas.append(json)
        r = paginas[json.get('pageToken')]
        if isinstance(r, Exception):
            raise r
        return r if isinstance(r, FakeResp) else FakeResp(r)

    monkeypatch.setattr('script.requests.post', fake_post)
    return paginas, llamadas


def negocio(nombre, **campos):
    return {'id': nombre, 'displayName': {'text': nombre}, **campos}


def test_busqueda_rechazada_lanza_error(places):
    paginas, _ = places
    paginas[None] = FakeResp({'error': {'status': 'PERMISSION_DENIED', 'message': 'API no activada'}}, 403)
    with pytest.raises(script.PlacesError, match='PERMISSION_DENIED'):
        script.buscar('taller en Lorca', 'k')


def test_busqueda_sin_resultados_es_lista_vacia(places):
    paginas, _ = places
    paginas[None] = {}
    assert script.buscar('taller en Lorca', 'k') == ([], None)


def test_busqueda_recorre_las_tres_paginas(places):
    paginas, llamadas = places
    paginas[None] = {'places': [negocio('A')], 'nextPageToken': 't2'}
    paginas['t2'] = {'places': [negocio('B')], 'nextPageToken': 't3'}
    paginas['t3'] = {'places': [negocio('C')], 'nextPageToken': 't4'}

    negocios, error = script.buscar('taller en Lorca', 'k')

    assert [n['id'] for n in negocios] == ['A', 'B', 'C']
    assert error is None
    assert len(llamadas) == script.MAX_PAGINAS  # no pide una cuarta aunque haya token


def test_si_falla_una_pagina_siguiente_se_queda_con_lo_anterior(places):
    paginas, _ = places
    paginas[None] = {'places': [negocio('A')], 'nextPageToken': 't2'}
    paginas['t2'] = requests.ConnectionError('sin red')

    negocios, error = script.buscar('taller en Lorca', 'k')

    assert [n['id'] for n in negocios] == ['A']
    assert isinstance(error, requests.ConnectionError)


def test_fila_lead_filtra_con_web_cerrados_y_sin_nombre():
    assert script.fila_lead(negocio('Con web', websiteUri='https://b.test'), 'Taller') is None
    assert script.fila_lead(negocio('Cerrado', businessStatus='CLOSED_PERMANENTLY'), 'Taller') is None
    assert script.fila_lead({'id': 'x', 'formattedAddress': 'sin nombre'}, 'Taller') is None

    lead = script.fila_lead(negocio('Taller A', formattedAddress='X', nationalPhoneNumber='968 00 00 00'), 'Taller')
    assert (lead['Nombre del negocio'], lead['Tipo teléfono'], lead['Reseñas']) == ('Taller A', 'Fijo', '0')


def test_web_que_es_solo_una_red_social_sigue_siendo_lead():
    lead = script.fila_lead(negocio('Fisio Ana', websiteUri='https://www.facebook.com/fisioana', userRatingCount=40,
                                    rating=4.8, businessStatus='OPERATIONAL', photos=[{}] * 6,
                                    regularOpeningHours={'periods': []}), 'Fisioterapia')
    assert lead['Web actual'] == 'https://www.facebook.com/fisioana'
    assert (lead['Reseñas'], lead['Valoración'], lead['Horario'], lead['Fotos']) == ('40', '4.8', 'True', '6')


def test_limite_diario(tmp_path):
    uso = tmp_path / 'usage.json'
    for _ in range(script.LIMITE_DIARIO):
        assert script.consumir_busqueda_diaria(uso, hoy='2026-11-06')
    assert not script.consumir_busqueda_diaria(uso, hoy='2026-11-06')
    assert script.consumir_busqueda_diaria(uso, hoy='2026-11-07')  # nuevo día
    assert json.loads(uso.read_text()) == {'fecha': '2026-11-07', 'contador': 1}


def test_elegir_busqueda_no_repite():
    hechas = [f'{t} en {z}' for t in script.TIPOS_NEGOCIO for z in script.ZONAS]
    libre = hechas.pop(5)
    tipo, zona = script.elegir_busqueda({'hechas': hechas}, rng=random.Random(1))
    assert f'{tipo} en {zona}' == libre


def test_todos_los_sectores_tienen_peso():
    assert set(script.PESOS) == set(script.TIPOS_NEGOCIO)


def test_cargar_estado_descarta_la_cola_antigua(tmp_path):
    ruta = tmp_path / 'search_state.json'
    ruta.write_text(json.dumps({'place_ids_pendientes': ['a'], 'tipo': 'x', 'hechas': ['fisioterapia en Elche']}))
    assert script.cargar_estado(ruta) == {'hechas': ['fisioterapia en Elche'], 'metricas': []}


def test_resumen_metricas_ordena_por_nuevos_por_busqueda():
    metricas = [
        {'tipo': 'fontanero', 'zona': 'Lorca', 'resultados': 60, 'sin_web': 8, 'con_movil': 5, 'nuevos': 8},
        {'tipo': 'fisioterapia', 'zona': 'Lorca', 'resultados': 40, 'sin_web': 2, 'con_movil': 1, 'nuevos': 1},
        {'tipo': 'fisioterapia', 'zona': 'Cieza', 'resultados': 20, 'sin_web': 3, 'con_movil': 2, 'nuevos': 3},
    ]
    por_tipo = script.resumen_metricas(metricas, 'tipo')
    assert list(por_tipo) == ['fontanero', 'fisioterapia']
    assert por_tipo['fisioterapia'] == {'busquedas': 2, 'resultados': 60, 'sin_web': 5, 'con_movil': 3, 'nuevos': 4}


def test_main_guarda_leads_y_metricas(places, csv, monkeypatch):
    paginas, _ = places
    monkeypatch.setattr('comun.rutas.CSV_FILE', csv)
    monkeypatch.setenv('GOOGLE_PLACES_API_KEY', 'k')
    monkeypatch.setattr(script, 'elegir_busqueda', lambda estado: ('taller mecánico', 'Lorca'))
    paginas[None] = {'places': [
        negocio('Taller Nuevo', formattedAddress='C. X, 1, 30800 Lorca, Spain', nationalPhoneNumber='612 11 12 22'),
        negocio('Taller Pepe', formattedAddress='C. Sol, 5, 30001 Murcia, Murcia, Spain'),  # ya estaba
        negocio('Con web', websiteUri='https://conweb.test'),
    ], 'nextPageToken': 't2'}
    paginas['t2'] = FakeResp({'error': {'status': 'RESOURCE_EXHAUSTED'}}, 429)

    assert script.main([]) == 1  # avisa del fallo de la página 2, pero guarda lo de la 1

    nombres = list(leads_csv.leer(csv)['Nombre del negocio'])
    assert nombres == ['Taller Pepe', 'Fisio Mar', 'Taller Nuevo']
    estado = json.loads(script.rutas.SEARCH_STATE_FILE.read_text())
    assert estado['hechas'] == ['taller mecánico en Lorca']
    assert estado['metricas'][0] | {'fecha': ''} == {
        'fecha': '', 'tipo': 'taller mecánico', 'zona': 'Lorca',
        'resultados': 3, 'sin_web': 2, 'con_movil': 1, 'nuevos': 1,
    }


def test_main_no_marca_la_busqueda_si_falla_la_primera_pagina(places, monkeypatch):
    paginas, _ = places
    monkeypatch.setenv('GOOGLE_PLACES_API_KEY', 'k')
    monkeypatch.setattr(script, 'elegir_busqueda', lambda estado: ('taller mecánico', 'Lorca'))
    paginas[None] = FakeResp({'error': {'status': 'PERMISSION_DENIED'}}, 403)

    assert script.main([]) == 1
    assert not script.rutas.SEARCH_STATE_FILE.exists()

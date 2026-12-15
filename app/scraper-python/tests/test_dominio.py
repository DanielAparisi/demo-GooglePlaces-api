import json
from pathlib import Path

import pytest

from comun.dominio import ciudad_de, limpiar_dato, nombre_comercial, tipo_telefono


CASOS = json.loads((Path(__file__).parent / 'casos_dominio.json').read_text(encoding='utf-8'))


@pytest.mark.parametrize('ubicacion, ciudad', CASOS['ciudad'])
def test_ciudad_de(ubicacion, ciudad):
    assert ciudad_de(ubicacion) == ciudad


def test_ciudad_de_none():
    assert ciudad_de(None) == ''


@pytest.mark.parametrize('telefono, movil', CASOS['movil'])
def test_tipo_telefono_coincide_con_node(telefono, movil):
    assert (tipo_telefono(telefono) == 'Móvil') is movil


@pytest.mark.parametrize('sucio, limpio', CASOS['limpiar_dato'])
def test_limpiar_dato_coincide_con_node(sucio, limpio):
    assert limpiar_dato(sucio) == limpio


def test_nombre_comercial():
    assert nombre_comercial('REFORMAS DE LEVANTE - Reformas en Cartagena') == 'Reformas De Levante'
    assert nombre_comercial('Taller Pepe - Mecánica') == 'Taller Pepe'


def test_telefono_canonico_unifica_formatos():
    from comun.dominio import telefono_canonico
    for t in ('612 345 678', '+34612345678', '34612345678', '612-34-56-78', '(612) 345678'):
        assert telefono_canonico(t) == '34612345678', t
    assert telefono_canonico('') == '' and telefono_canonico(None) == ''

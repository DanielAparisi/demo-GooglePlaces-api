import json
import pytest

def test_listar_devuelve_los_mas_recientes_primero_con_campos_calculados(env):
    leads = env.client.get('/api/leads').json()

    assert [l['id'] for l in leads] == [2, 1, 0]
    por_id = {l['id']: l for l in leads}
    assert por_id[0]['sector'] == 'reformas'
    assert por_id[0]['Tipo teléfono'] == 'Móvil'
    assert por_id[1]['Tipo teléfono'] == 'Fijo'
    assert por_id[2]['Tipo teléfono'] == ''
    for l in leads:
        assert 0 <= l['oportunidad'] <= 100
        assert l['oportunidad_nivel'] in ('Alta', 'Media', 'Baja')
        assert l['oportunidad_motivos']


def test_listar_marca_emails_ya_enviados(env):
    env.write_log('email', [{'email': ' obras@example.test '}])

    por_id = {l['id']: l for l in env.client.get('/api/leads').json()}

    assert por_id[0]['email_enviado'] is True
    assert por_id[2]['email_enviado'] is False


def test_seleccionar_por_id_actualiza_el_csv(env):
    r = env.client.patch('/api/leads/select', json={'ids': [0, 2], 'selected': True})

    assert r.status_code == 200
    assert list(env.csv['selected']) == ['True', 'False', 'True']


def test_seleccionar_ignora_ids_inexistentes(env):
    r = env.client.patch('/api/leads/select', json={'ids': [99], 'selected': True})

    assert r.status_code == 200
    assert set(env.csv['selected']) == {'False'}


def test_seleccionar_todos_y_limpiar(env):
    env.client.patch('/api/leads/select-all', json={'selected': True})
    assert set(env.csv['selected']) == {'True'}

    env.client.patch('/api/leads/select-all', json={'selected': False})
    assert set(env.csv['selected']) == {'False'}


def test_seleccionar_sin_email_previo(env):
    env.write_log('email', [{'email': 'obras@example.test'}])

    r = env.client.patch('/api/leads/select-not-emailed')

    # Lead 0 ya recibió email, lead 1 no tiene email: solo queda el 2
    assert r.json() == {'ok': True, 'selected': 1}
    assert list(env.csv['selected']) == ['False', 'False', 'True']


def test_actualizar_llamada_guarda_estado_y_fecha(env):
    r = env.client.patch('/api/leads/1/llamada', json={'estado': 'Interesado'})

    assert r.status_code == 200
    fila = env.csv.loc[1]
    assert fila['Llamada'] == 'Interesado'
    assert fila['Fecha llamada'] != ''


def test_deshacer_llamada_limpia_la_fecha(env):
    env.client.patch('/api/leads/1/llamada', json={'estado': 'Interesado'})
    env.client.patch('/api/leads/1/llamada', json={'estado': ''})

    fila = env.csv.loc[1]
    assert fila['Llamada'] == '' and fila['Fecha llamada'] == ''


def test_llamada_con_estado_invalido_es_400(env):
    r = env.client.patch('/api/leads/1/llamada', json={'estado': 'Compra ya'})

    assert r.status_code == 400
    assert env.csv.loc[1]['Llamada'] == ''


def test_llamada_de_lead_inexistente_es_404(env):
    r = env.client.patch('/api/leads/99/llamada', json={'estado': 'Interesado'})

    assert r.status_code == 404


def test_status_cuenta_los_envios_de_cada_canal(env):
    env.write_log('whatsapp', [{'n': 1}, {'n': 2}])
    env.write_log('email', [{'email': 'a'}])

    assert env.client.get('/api/status').json() == {'enviados': 2, 'emails_enviados': 1, 'ig_enviados': 0}


def test_status_tolera_un_log_a_medio_escribir(env):
    (env.root / 'email_log.json').write_text('{"enviados": [', encoding='utf-8')

    assert env.client.get('/api/status').json()['emails_enviados'] == 0


# ── Alta manual ───────────────────────────────────────────────────────────────

NUEVO = {'nombre': 'Fontanería Ruiz', 'telefono': '655 11 22 33', 'ciudad': 'Molina de Segura',
         'sector': 'Fontanería', 'fuente': 'milanuncios', 'nota': 'Anuncio destacado'}


def test_alta_manual_crea_el_lead_al_final_con_fuente_y_nota(env):
    r = env.client.post('/api/leads', json=NUEVO)

    assert r.status_code == 201 and r.json()['id'] == 3
    fila = env.csv.loc[3]
    assert fila['Nombre del negocio'] == 'Fontanería Ruiz' and fila['Fuente'] == 'milanuncios'
    assert fila['Tipo teléfono'] == 'Móvil' and fila['selected'] == 'False' and fila['Nota'] == 'Anuncio destacado'
    assert fila['Ubicación'] == 'Molina de Segura, España'
    assert len(env.csv) == 4, 'los existentes no se mueven'

    lead = next(l for l in env.client.get('/api/leads').json() if l['id'] == 3)
    assert lead['Fuente'] == 'milanuncios'
    assert next(l for l in env.client.get('/api/leads').json() if l['id'] == 0)['Fuente'] == 'google'


def test_alta_manual_rechaza_un_telefono_repetido_aunque_este_escrito_distinto(env):
    r = env.client.post('/api/leads', json={**NUEVO, 'telefono': '+34 612345678'})   # el de REFORMAS LEVANTE

    assert r.status_code == 409 and 'REFORMAS LEVANTE' in r.json()['detail']
    assert len(env.csv) == 3


def test_dos_altas_seguidas_con_el_mismo_numero_solo_crean_una(env):
    assert env.client.post('/api/leads', json=NUEVO).status_code == 201
    assert env.client.post('/api/leads', json={**NUEVO, 'nombre': 'Otro nombre'}).status_code == 409


@pytest.mark.parametrize('cambio, texto', [
    ({'nombre': '  '}, 'nombre'), ({'ciudad': ''}, 'ciudad'), ({'telefono': '12345'}, 'teléfono'),
    ({'telefono': '+44 7911 123456'}, 'teléfono'), ({'email': 'no-es-email'}, 'email'), ({'fuente': 'hackeo'}, 'Fuente'),
])
def test_alta_manual_valida_los_datos(env, cambio, texto):
    r = env.client.post('/api/leads', json={**NUEVO, **cambio})

    assert r.status_code == 400 and texto.lower() in r.json()['detail'].lower()
    assert len(env.csv) == 3


def test_alta_manual_funciona_con_un_csv_antiguo_sin_columnas_nuevas(env):
    df = env.csv.drop(columns=['Maqueta', 'Llamada'])
    df.to_csv(env.root / 'Leads Google Maps.csv', index=False, encoding='utf-8-sig')

    assert env.client.post('/api/leads', json=NUEVO).status_code == 201
    assert 'Fuente' in env.csv.columns


def test_la_ultima_respuesta_de_whatsapp_sale_en_el_lead_y_la_baja_no_se_pierde(env):
    (env.root / 'whatsapp_log.json').write_text(json.dumps({'respuestas': [
        {'telefono': '34612345678', 'texto': 'stop', 'baja': True, 'fecha': '2026-11-18T10:00:00Z'},
        {'telefono': '34612345678', 'texto': 'perdona, sí', 'baja': False, 'fecha': '2026-11-19T10:00:00Z'},
    ]}), encoding='utf-8')

    leads = {l['Nombre del negocio']: l for l in env.client.get('/api/leads').json()}

    assert leads['REFORMAS LEVANTE - Reformas en Cartagena']['respuesta'] == {
        'fecha': '2026-11-19T10:00:00Z', 'texto': 'perdona, sí', 'baja': True}
    assert leads['Taller Pepe']['respuesta'] is None

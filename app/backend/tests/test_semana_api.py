import json
import subprocess

import pytest

RESUMEN = {'semana': {'inicio': '2026-12-14', 'fin': '2026-12-20'}, 'nuevos': {'hechos': 3, 'objetivo': 10}}


def _ejecutar(monkeypatch, **respuesta):
    llamadas = []

    def run(cmd, **kw):
        llamadas.append((cmd, kw))
        return subprocess.CompletedProcess(cmd, respuesta.get('returncode', 0), respuesta.get('stdout', ''), respuesta.get('stderr', ''))

    monkeypatch.setattr('services.semana.subprocess.run', run)
    return llamadas


def test_devuelve_lo_que_calcula_el_script_de_envio(env, monkeypatch):
    llamadas = _ejecutar(monkeypatch, stdout=json.dumps(RESUMEN))

    r = env.client.get('/api/semana')

    assert r.status_code == 200 and r.json() == RESUMEN
    cmd, kw = llamadas[0]
    assert cmd[0] == 'node' and cmd[-2].endswith('send_whatsapp.js') and cmd[-1] == '--semana-json'
    assert kw['timeout'] > 0


@pytest.mark.parametrize('respuesta', [
    {'returncode': 1, 'stderr': 'Error: boom'},
    {'stdout': 'esto no es json'},
])
def test_si_el_script_falla_responde_502_con_un_mensaje_legible(env, monkeypatch, respuesta):
    _ejecutar(monkeypatch, **respuesta)

    r = env.client.get('/api/semana')

    assert r.status_code == 502 and 'estado semanal' in r.json()['detail']


def test_si_node_no_esta_o_tarda_demasiado_responde_502(env, monkeypatch):
    def run(*a, **k):
        raise subprocess.TimeoutExpired('node', 20)

    monkeypatch.setattr('services.semana.subprocess.run', run)
    assert env.client.get('/api/semana').status_code == 502

import pytest
import requests
from comun import ia


class Resp:
    def __init__(self, status=200, datos=None):
        self.status_code, self._datos, self.ok, self.text = status, datos or {}, status < 400, 'x'

    def json(self):
        return self._datos


def test_pide_a_ollama_con_el_modelo_y_las_opciones(monkeypatch):
    llamadas = []

    def post(url, json, timeout):
        llamadas.append((url, json))
        return Resp(datos={'message': {'content': '  Hola  '}})

    monkeypatch.setattr(ia.requests, 'post', post)
    monkeypatch.setenv('OLLAMA_MODEL', 'qwen2.5:3b')
    monkeypatch.setenv('OLLAMA_URL', 'http://otro:1234/')

    assert ia.generar('di hola', temperature=0.2, max_tokens=50, json_salida=True) == 'Hola'
    url, cuerpo = llamadas[0]
    assert url == 'http://otro:1234/api/chat'
    assert cuerpo['model'] == 'qwen2.5:3b' and cuerpo['stream'] is False and cuerpo['format'] == 'json'
    assert cuerpo['options'] == {'temperature': 0.2, 'num_predict': 50}


def test_modelo_por_defecto_y_sin_formato_json(monkeypatch):
    llamadas = []
    monkeypatch.setattr(ia.requests, 'post', lambda u, json, timeout: llamadas.append(json) or Resp(datos={'message': {'content': 'ok'}}))
    monkeypatch.delenv('OLLAMA_MODEL', raising=False)
    ia.generar('x')
    assert llamadas[0]['model'] == ia.MODELO_POR_DEFECTO and 'format' not in llamadas[0]


@pytest.mark.parametrize('respuesta, mensaje', [
    (Resp(404), 'ollama pull'),
    (Resp(500), '500'),
    (Resp(datos={'message': {'content': ''}}), 'vacía'),
])
def test_errores_claros(monkeypatch, respuesta, mensaje):
    monkeypatch.setattr(ia.requests, 'post', lambda *a, **k: respuesta)
    with pytest.raises(RuntimeError, match=mensaje):
        ia.generar('x')


def test_ollama_apagado_da_un_error_que_dice_que_hacer(monkeypatch):
    def post(*a, **k):
        raise requests.ConnectionError()

    monkeypatch.setattr(ia.requests, 'post', post)
    with pytest.raises(RuntimeError, match='ollama serve'):
        ia.generar('x')

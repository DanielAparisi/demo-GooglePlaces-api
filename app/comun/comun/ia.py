"""IA local y gratuita con Ollama, compartida por scripts y backend.

Ollama ejecuta un modelo de código abierto en tu propio ordenador: sin clave, sin coste y sin
que los datos de los leads salgan de tu máquina.

    Instalar:  curl -fsSL https://ollama.com/install.sh | sh
    Modelo:    ollama pull qwen2.5:7b

Variables del .env (opcionales): OLLAMA_MODEL (por defecto qwen2.5:7b; con poca RAM, qwen2.5:3b)
y OLLAMA_URL (por defecto http://localhost:11434).
"""
import os

import requests

MODELO_POR_DEFECTO = 'qwen2.5:7b'
URL_POR_DEFECTO = 'http://localhost:11434'
# La primera petición carga el modelo en memoria y en CPU puede tardar un par de minutos.
TIMEOUT_S = 300


def _modelo() -> str:
    return os.environ.get('OLLAMA_MODEL') or MODELO_POR_DEFECTO


def _url() -> str:
    return (os.environ.get('OLLAMA_URL') or URL_POR_DEFECTO).rstrip('/')


def generar(prompt: str, *, temperature: float = 0.7, max_tokens: int = 500, json_salida: bool = False) -> str:
    """Devuelve el texto del modelo. Lanza RuntimeError con un mensaje claro si no puede."""
    cuerpo = {
        'model': _modelo(),
        'messages': [{'role': 'user', 'content': prompt}],
        'stream': False,
        'options': {'temperature': temperature, 'num_predict': max_tokens},
    }
    if json_salida:
        cuerpo['format'] = 'json'
    try:
        resp = requests.post(f'{_url()}/api/chat', json=cuerpo, timeout=TIMEOUT_S)
    except requests.ConnectionError as e:
        raise RuntimeError(f'Ollama no está arrancado en {_url()} (ollama serve)') from e
    except requests.Timeout as e:
        raise RuntimeError(f'Ollama no respondió en {TIMEOUT_S}s') from e
    if resp.status_code == 404:
        raise RuntimeError(f'Falta el modelo: ollama pull {_modelo()}')
    if not resp.ok:
        raise RuntimeError(f'Ollama respondió {resp.status_code}: {resp.text[:200]}')
    texto = (resp.json().get('message') or {}).get('content', '').strip()
    if not texto:
        raise RuntimeError('Ollama devolvió una respuesta vacía')
    return texto

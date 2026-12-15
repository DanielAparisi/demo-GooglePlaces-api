"""Estado del envío semanal de WhatsApp para el panel.

El cálculo (candidatos, seguimientos, cupos…) vive en app/whatsApp_node/lib/semanal.js,
el mismo código que decide a quién se escribe. Aquí solo se ejecuta `--semana-json`, que
no conecta con WhatsApp ni escribe nada, y se devuelve su resultado.
"""
import json
import subprocess

from core.errors import UpstreamError
from core.settings import Settings

TIMEOUT_S = 20


class SemanaService:
    def __init__(self, settings: Settings):
        self._settings = settings

    def resumen(self) -> dict:
        s = self._settings
        try:
            r = subprocess.run(['node', str(s.send_whatsapp_script), '--semana-json'], cwd=s.root,
                               capture_output=True, text=True, timeout=TIMEOUT_S)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise UpstreamError(f'No se pudo calcular el estado semanal: {e}') from e
        if r.returncode != 0:
            raise UpstreamError(f'No se pudo calcular el estado semanal: {r.stderr.strip()[-200:] or "error de Node"}')
        try:
            return json.loads(r.stdout)
        except json.JSONDecodeError as e:
            raise UpstreamError('El estado semanal no tiene un formato válido') from e

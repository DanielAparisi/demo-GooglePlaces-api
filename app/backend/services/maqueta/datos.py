"""Datos reales del lead, ya limpios. Los componentes no leen el CSV directamente."""
import re
from dataclasses import dataclass
from urllib.parse import quote, urlparse

from core.domain import ciudad_de, limpiar_dato, nombre_comercial

from .sectores import Sector, sector_para

REDES = ['Instagram', 'Facebook', 'TikTok', 'YouTube', 'LinkedIn', 'Twitter']

def url_segura(valor) -> str | None:
    """Solo enlaces http(s): nada de javascript:, data:…"""
    valor = str(valor or '').strip()
    try:
        url = urlparse(valor)
    except ValueError:
        return None
    return valor if url.scheme in ('http', 'https') and url.netloc else None


def _numero(valor) -> float | None:
    try:
        return float(str(valor).replace(',', '.'))
    except (TypeError, ValueError):
        return None


def prueba_social(lead: dict) -> tuple[float, int] | None:
    """(valoración, reseñas) solo si es buena y real: ≥ 4,0 con ≥ 5 reseñas."""
    nota, resenas = _numero(lead.get('Valoración')), _numero(lead.get('Reseñas'))
    if nota is None or resenas is None or nota < 4.0 or resenas < 5:
        return None
    return round(nota, 1), int(resenas)


def whatsapp_de(lead: dict) -> str | None:
    """Número para wa.me si el teléfono es un móvil español."""
    if lead.get('Tipo teléfono') != 'Móvil':
        return None
    digitos = re.sub(r'\D', '', str(lead.get('Teléfono') or ''))
    if len(digitos) == 9:
        digitos = '34' + digitos
    return digitos if len(digitos) == 11 and digitos.startswith('34') else None




@dataclass(frozen=True)
class Negocio:
    sector: Sector
    nombre: str
    etiqueta: str
    ciudad: str                       # '' si no se sabe
    direccion: str
    telefono: str
    tel_href: str
    whatsapp: str | None
    email: str
    prueba: tuple[float, int] | None
    redes: list

    @property
    def que_y_donde(self) -> str:
        return f'{self.etiqueta} en {self.ciudad}' if self.ciudad else self.etiqueta

    def trato(self, tu: str, usted: str) -> str:
        return usted if self.sector.usted else tu

    def enlace_whatsapp(self, mensaje: str = '') -> str | None:
        if not self.whatsapp:
            return None
        return f'https://wa.me/{self.whatsapp}' + (f'?text={quote(mensaje)}' if mensaje else '')


def negocio_de(lead: dict) -> Negocio:
    sector = sector_para(lead)
    ciudad = limpiar_dato(ciudad_de(lead.get('Ubicación', '')), 50)
    telefono = limpiar_dato(lead.get('Teléfono', ''), 30)
    return Negocio(
        sector=sector,
        nombre=nombre_comercial(limpiar_dato(lead.get('Nombre del negocio'))) or 'Tu negocio',
        etiqueta=sector.etiqueta or limpiar_dato(lead.get('Categoría'), 40) or 'Negocio local',
        ciudad=ciudad if ciudad != '—' else '',
        direccion=limpiar_dato(lead.get('Ubicación', ''), 200),
        telefono=telefono,
        tel_href=re.sub(r'[^\d+]', '', telefono),
        whatsapp=whatsapp_de(lead),
        email=limpiar_dato(lead.get('Email', ''), 100),
        prueba=prueba_social(lead),
        redes=[(r, u) for r in REDES if (u := url_segura(lead.get(r)))],
    )

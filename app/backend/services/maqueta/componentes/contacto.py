"""Contacto: datos reales del lead, botones grandes y mapa."""
from html import escape as e
from urllib.parse import quote_plus

from ..datos import Negocio
from ..iconos import WHATSAPP, icono
from .ui import botones, encabezado

CSS = """
.contacto{display:grid;gap:32px}
@media (min-width:768px){.contacto{grid-template-columns:1fr 1.1fr}}
.datos{list-style:none;display:grid;gap:10px;margin-bottom:24px}
.datos li{display:flex;gap:14px;align-items:center;background:#fff;border:1px solid var(--borde);border-radius:var(--radio);padding:14px 16px;line-height:1.35}
.datos .ico{color:var(--acento)}
.datos small{display:block;font-size:13px}
.datos a,.datos strong{font-weight:700;color:var(--tinta);text-decoration:none;overflow-wrap:anywhere}
.mapa{width:100%;height:100%;min-height:320px;border:0;border-radius:var(--radio);background:var(--acento-suave)}
"""


def _dato(dibujo: str, etiqueta: str, valor: str) -> str:
    return f'<li>{dibujo}<div><small>{etiqueta}</small>{valor}</div></li>'


def render(n: Negocio, textos: dict) -> str:
    datos = []
    if n.tel_href:
        datos.append(_dato(icono('telefono'), 'Teléfono', f'<a href="tel:{e(n.tel_href)}">{e(n.telefono)}</a>'))
    if n.whatsapp:
        datos.append(_dato(WHATSAPP, 'WhatsApp', f'<a href="{e(n.enlace_whatsapp())}">Escríbenos</a>'))
    if n.email:
        datos.append(_dato(icono('mail'), 'Email', f'<a href="mailto:{e(n.email)}">{e(n.email)}</a>'))
    if n.direccion:
        datos.append(_dato(icono('pin'), 'Dirección', f'<strong>{e(n.direccion)}</strong>'))
    mapa = ''
    if n.direccion:
        src = f'https://www.google.com/maps?q={quote_plus(n.direccion)}&output=embed'
        mapa = f'<iframe class="mapa" loading="lazy" title="Mapa de {e(n.nombre)}" src="{e(src)}"></iframe>'
    sub = f"{n.trato('Llámanos o escríbenos', 'Llámenos o escríbanos')} y {n.trato('te', 'le')} atendemos."
    return f"""<section class="bloque suave" id="contacto"><div class="contenedor contacto">
<div>
{encabezado('Contacto', n.sector.accion, sub)}
<ul class="datos">{''.join(datos)}</ul>
{botones(n)}
</div>
{mapa}
</div></section>"""

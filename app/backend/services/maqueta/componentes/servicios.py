"""Tarjetas de servicios; con móvil, cada una abre WhatsApp con la consulta ya escrita."""
from html import escape as e

from ..datos import Negocio
from ..iconos import icono
from .ui import encabezado

CSS = """
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.card{display:flex;flex-direction:column;background:#fff;border:1px solid var(--borde);border-radius:var(--radio);padding:24px;transition:transform .2s,box-shadow .2s,border-color .2s}
.card:hover{transform:translateY(-4px);border-color:var(--acento);box-shadow:0 18px 36px -24px rgba(15,23,42,.45)}
.card>.ico{width:50px;height:50px;padding:13px;border-radius:14px;color:var(--acento);background:var(--acento-suave);margin-bottom:16px}
.card p{margin-top:6px;font-size:16px}
.consulta{margin-top:auto;padding-top:16px;font-size:15px;font-weight:700;color:var(--acento);text-decoration:none}
.consulta:hover{text-decoration:underline}
"""


def _tarjeta(n: Negocio, s: dict) -> str:
    enlace = n.enlace_whatsapp(f'Hola, quería preguntar por: {s["titulo"]}')
    consulta = f'<a class="consulta" href="{e(enlace)}">{n.trato("Pregúntanos", "Consúltenos")} →</a>' if enlace else ''
    return f'<article class="card">{icono(s["icono"])}<h3>{e(s["titulo"])}</h3><p>{e(s["texto"])}</p>{consulta}</article>'


def render(n: Negocio, textos: dict) -> str:
    tarjetas = ''.join(_tarjeta(n, s) for s in textos['servicios'])
    sub = f'{n.que_y_donde} y alrededores.' if n.ciudad else f'{n.etiqueta}.'
    return f"""<section class="bloque" id="servicios"><div class="contenedor">
{encabezado('Qué hacemos', n.sector.titulo_servicios, sub)}
<div class="grid">{tarjetas}</div>
</div></section>"""

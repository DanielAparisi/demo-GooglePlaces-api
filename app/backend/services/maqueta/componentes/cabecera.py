"""Franja de aviso (obligatoria) y cabecera fija."""
from html import escape as e

from ..datos import Negocio
from ..iconos import icono

CSS = """
.aviso{background:#fef3c7;color:#78350f;font-size:13px;text-align:center;padding:7px 16px;line-height:1.4}
header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.9);backdrop-filter:saturate(1.4) blur(12px);border-bottom:1px solid var(--borde)}
header .contenedor{display:flex;align-items:center;justify-content:space-between;gap:12px;height:66px}
.logo{display:flex;align-items:center;gap:10px;min-width:0;font-weight:800;font-size:18px;color:var(--tinta);letter-spacing:-.02em;text-decoration:none}
.logo b{flex-shrink:0;display:grid;place-items:center;width:36px;height:36px;border-radius:11px;background:var(--acento);color:#fff;font-size:17px}
.logo span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
header nav{display:none;gap:28px;font-size:15px;font-weight:600}
header nav a{text-decoration:none;color:var(--texto)}
header nav a:hover{color:var(--acento)}
@media (min-width:900px){header nav{display:flex}}
.tel-cab{flex-shrink:0;display:inline-flex;align-items:center;gap:7px;min-height:44px;padding:0 14px;border-radius:999px;background:var(--acento-suave);color:var(--acento-oscuro);font-weight:800;font-size:15px;text-decoration:none;white-space:nowrap}
.tel-cab .ico{width:18px;height:18px}
"""


def aviso(n: Negocio) -> str:
    return (f'<div class="aviso">Propuesta de diseño preparada para {e(n.nombre)}. '
            'No es su web oficial. Textos y fotos de ejemplo.</div>')


def render(n: Negocio, textos: dict) -> str:
    tel = (f'<a class="tel-cab" href="tel:{e(n.tel_href)}">{icono("telefono")}{e(n.telefono)}</a>'
           if n.tel_href else '')
    return f"""{aviso(n)}
<header><div class="contenedor">
<a class="logo" href="#"><b aria-hidden="true">{e(n.nombre[:1].upper())}</b><span>{e(n.nombre)}</span></a>
<nav aria-label="Secciones"><a href="#servicios">{e(n.sector.titulo_servicios)}</a><a href="#proceso">Cómo trabajamos</a><a href="#preguntas">Preguntas</a><a href="#contacto">Contacto</a></nav>
{tel}
</div></header>"""

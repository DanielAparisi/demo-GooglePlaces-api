"""Preguntas frecuentes plegables (sin JavaScript)."""
from html import escape as e

from ..datos import Negocio
from .ui import encabezado

CSS = """
.estrecho{max-width:760px}
details{background:#fff;border:1px solid var(--borde);border-radius:var(--radio);padding:0 20px;margin-top:10px}
summary{display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:60px;cursor:pointer;font-weight:700;color:var(--tinta);list-style:none}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-size:26px;font-weight:400;color:var(--acento)}
details[open] summary::after{content:"–"}
details p{padding:0 0 18px}
"""


def render(n: Negocio, textos: dict) -> str:
    items = ''.join(f'<details><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in n.sector.preguntas)
    return f"""<section class="bloque" id="preguntas"><div class="contenedor estrecho">
{encabezado('Dudas habituales', 'Preguntas frecuentes')}
{items}
</div></section>"""

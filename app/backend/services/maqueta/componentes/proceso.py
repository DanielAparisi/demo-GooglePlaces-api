"""Cómo se trabaja, en tres pasos."""
from html import escape as e

from ..datos import Negocio
from .ui import encabezado

CSS = """
.pasos{list-style:none;display:grid;gap:26px;margin-top:32px}
.pasos li{position:relative;display:flex;gap:18px}
.num{flex-shrink:0;display:grid;place-items:center;width:48px;height:48px;border-radius:50%;background:#fff;border:2px solid var(--acento);color:var(--acento);font-weight:850;font-size:19px}
.pasos li:not(:last-child)::before{content:"";position:absolute;left:23px;top:52px;bottom:-22px;width:2px;background:var(--borde)}
.pasos p{margin-top:4px;font-size:16px}
@media (min-width:768px){.pasos{grid-template-columns:repeat(3,1fr)}.pasos li{display:block}.num{margin-bottom:18px}.pasos li:not(:last-child)::before{left:60px;right:-14px;top:23px;bottom:auto;width:auto;height:2px}}
"""


def render(n: Negocio, textos: dict) -> str:
    items = ''.join(f'<li><span class="num">{i}</span><div><h3>{e(t)}</h3><p>{e(x)}</p></div></li>'
                    for i, (t, x) in enumerate(n.sector.pasos, 1))
    titulo = 'Su primera visita' if n.sector.usted else 'Así de fácil'
    return f"""<section class="bloque" id="proceso"><div class="contenedor">
{encabezado('Cómo trabajamos', titulo)}
<ol class="pasos">{items}</ol>
</div></section>"""

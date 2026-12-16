"""Banda oscura con las tres razones para elegir el negocio."""
from html import escape as e

from ..datos import Negocio
from ..iconos import icono
from .ui import encabezado

CSS = """
.noche{background:var(--noche);color:#cbd5e1}
.noche h2,.noche h3{color:#fff}
.noche .antetitulo{color:var(--brillo)}
.ventajas{display:grid;gap:14px;margin-top:32px}
@media (min-width:768px){.ventajas{grid-template-columns:repeat(3,1fr)}}
.ventaja{border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.04);border-radius:var(--radio);padding:24px}
.ventaja .ico{width:30px;height:30px;color:var(--brillo);margin-bottom:14px}
.ventaja p{margin-top:6px;font-size:16px}
"""


def render(n: Negocio, textos: dict) -> str:
    items = ''.join(f'<div class="ventaja">{icono(v["icono"])}<h3>{e(v["titulo"])}</h3><p>{e(v["texto"])}</p></div>'
                    for v in textos['ventajas'])
    titulo = n.trato('Por qué elegirnos', 'Por qué confiar en nosotros')
    return f"""<section class="bloque noche"><div class="contenedor">
{encabezado('Nuestra forma de trabajar', titulo)}
<div class="ventajas">{items}</div>
</div></section>"""

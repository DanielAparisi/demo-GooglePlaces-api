"""Pie con las redes reales y barra fija de contacto en el móvil."""
from html import escape as e

from ..datos import Negocio
from .ui import boton_principal, boton_whatsapp

CSS = """
footer{background:var(--noche);color:#cbd5e1;padding:36px 0;font-size:15px}
footer .contenedor{display:flex;flex-wrap:wrap;justify-content:space-between;gap:14px}
footer strong{color:#fff;display:block;font-size:17px}
footer a{color:#fff}
.redes{display:flex;flex-wrap:wrap;gap:18px}
.barra{position:fixed;inset:auto 0 0 0;z-index:20;display:flex;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(255,255,255,.96);border-top:1px solid var(--borde)}
.barra .btn{flex:1;padding:0 12px}
@media (min-width:768px){.barra{display:none}}
"""


def render(n: Negocio, textos: dict) -> str:
    redes = ''.join(f'<a href="{e(u)}" rel="noopener" target="_blank">{r}</a>' for r, u in n.redes)
    barra = ''
    if n.tel_href or n.whatsapp:
        llamar = boton_principal(n, 'Llamar') if n.tel_href else ''
        barra = f'<nav class="barra" aria-label="Contacto rápido">{llamar}{boton_whatsapp(n)}</nav>'
    return f"""<footer><div class="contenedor">
<div><strong>{e(n.nombre)}</strong>© {e(n.que_y_donde)}</div>
{f'<div class="redes">{redes}</div>' if redes else ''}
</div></footer>
{barra}"""

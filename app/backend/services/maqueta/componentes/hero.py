"""Primera pantalla: nombre, qué hace y dónde, acción y prueba social real."""
from html import escape as e

from ..datos import Negocio
from ..iconos import icono
from .ilustraciones import dibujo
from .ui import botones

CSS = """
.hero{position:relative;overflow:hidden;background:var(--hero);color:var(--hero-texto);padding:48px 0 60px}
.hero::after{content:"";position:absolute;width:560px;height:560px;right:-220px;top:-260px;border-radius:50%;background:radial-gradient(closest-side,var(--brillo),transparent);opacity:.28}
.hero .contenedor{position:relative;z-index:1;display:grid;gap:36px;align-items:center}
.lugar{display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.1em;color:var(--hero-tinta);padding:7px 14px;border-radius:999px;border:1px solid var(--brillo)}
.lugar .ico{width:16px;height:16px;color:var(--brillo)}
.hero h1{color:var(--hero-tinta);font-size:clamp(38px,9vw,68px);font-weight:850;letter-spacing:-.035em;line-height:1.02;margin:18px 0 14px;overflow-wrap:break-word}
.eslogan{font-size:clamp(21px,4vw,27px);font-weight:700;color:var(--hero-tinta);line-height:1.25;margin-bottom:12px}
.intro{max-width:560px;margin-bottom:26px}
.estrellas{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:22px;font-size:15px;color:var(--hero-tinta);font-weight:600}
.estrellas b{color:#f59e0b;letter-spacing:2px;font-size:18px}
.dibujo{width:100%;max-width:460px;height:auto;margin:0 auto;display:block}
@media (max-width:767px){.hero .dibujo{max-width:300px}}
@media (min-width:900px){.hero{padding:88px 0 104px}.hero .contenedor{grid-template-columns:1.15fr 1fr}}
"""


def render(n: Negocio, textos: dict) -> str:
    estrellas = ''
    if n.prueba:
        nota, resenas = n.prueba
        llenas = '★' * round(nota) + '☆' * (5 - round(nota))
        estrellas = (f'<p class="estrellas"><b aria-hidden="true">{llenas}</b>'
                     f'{str(nota).replace(".", ",")} · {resenas} reseñas en Google</p>')
    return f"""<section class="hero"><div class="contenedor">
<div>
<p class="lugar">{icono("pin")}{e(n.que_y_donde)}</p>
<h1>{e(n.nombre)}</h1>
<p class="eslogan">{e(textos['eslogan'])}</p>
<p class="intro">{e(textos['intro'])}</p>
{botones(n)}
{estrellas}
</div>
{dibujo(n.sector.ilustracion)}
</div></section>"""

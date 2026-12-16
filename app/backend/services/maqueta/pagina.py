"""Compone la página: las mismas secciones, en el mismo orden, para cualquier negocio."""
from html import escape as e

from .componentes import cabecera, contacto, hero, pie, preguntas, proceso, servicios, trabajos, ui, ventajas
from .datos import Negocio

CSS_BASE = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%;scroll-padding-top:72px}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--texto);background:var(--fondo);line-height:1.6;font-size:17px;padding-bottom:76px}
@media (min-width:768px){body{padding-bottom:0}}
a{color:inherit}
a:focus-visible,summary:focus-visible{outline:3px solid var(--brillo);outline-offset:3px}
h1,h2,h3{color:var(--tinta);letter-spacing:-.02em;line-height:1.15}
h2{font-size:clamp(28px,5vw,40px);font-weight:850;margin-top:8px}
h3{font-size:18px;font-weight:750}
.ico{width:22px;height:22px;flex-shrink:0}
.contenedor{max-width:1120px;margin:0 auto;padding:0 20px}
.bloque{padding:64px 0}
@media (min-width:768px){.bloque{padding:100px 0}}
@supports (animation-timeline:view()){@media (prefers-reduced-motion:no-preference){.card,.ventaja,.pasos li,.foto{animation:entra linear both;animation-timeline:view();animation-range:entry 0% entry 70%}@keyframes entra{from{opacity:0;translate:0 24px}}}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
"""


# Un único modelo de página para todos los negocios: cambian los datos, textos y colores, nunca el orden.
SECCIONES = [hero, servicios, proceso, ventajas, trabajos, preguntas, contacto]


def componer(n: Negocio, textos: dict) -> str:
    colores = ';'.join(f'--{k}:{v}' for k, v in n.sector.colores.items())
    css = ''.join([CSS_BASE, ui.CSS, cabecera.CSS, *(s.CSS for s in SECCIONES), pie.CSS])
    cuerpo = '\n'.join(s.render(n, textos) for s in SECCIONES)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="{n.sector.colores['noche']}">
<title>{e(n.nombre)} · {e(n.que_y_donde)} (propuesta de web)</title>
<meta name="description" content="Propuesta de diseño de web para {e(n.nombre)}.">
<style>:root{{{colores};--radio:18px}}{css}</style>
</head>
<body>
{cabecera.render(n, textos)}
<main>
{cuerpo}
</main>
{pie.render(n, textos)}
</body>
</html>
"""

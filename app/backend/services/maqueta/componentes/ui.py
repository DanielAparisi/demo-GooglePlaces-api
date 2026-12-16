"""Piezas reutilizables: botones, encabezados de sección y huecos de foto."""
from html import escape as e

from ..datos import Negocio
from ..iconos import WHATSAPP, icono

CSS = """
.btn{display:inline-flex;align-items:center;justify-content:center;gap:9px;min-height:52px;padding:0 24px;border-radius:999px;background:var(--acento);color:#fff;font-weight:700;font-size:16px;text-decoration:none;border:2px solid var(--acento);box-shadow:0 8px 20px -10px var(--acento);transition:transform .15s,box-shadow .15s,background .15s}
.btn:hover{background:var(--acento-oscuro);border-color:var(--acento-oscuro);transform:translateY(-2px)}
.btn:active{transform:translateY(0) scale(.98)}
.btn.sec{background:#fff;color:var(--tinta);border-color:var(--borde);box-shadow:none}
.btn.sec:hover{border-color:var(--acento)}
.btn.sec .ico{color:#16a34a}
.acciones{display:flex;flex-wrap:wrap;gap:12px}
.acciones .btn{flex:1 1 220px}
@media (min-width:768px){.acciones .btn{flex:0 0 auto}}
.antetitulo{font-size:13px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--acento)}
.sub{margin:10px 0 36px;max-width:620px;font-size:18px}
.foto{aspect-ratio:4/3;border-radius:var(--radio);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;text-align:center;padding:12px;color:var(--acento-oscuro);background:radial-gradient(circle at 25% 20%,#fff,transparent 60%),var(--acento-suave);border:1px dashed var(--acento)}
.foto .ico{width:32px;height:32px;opacity:.7}
.foto figcaption{font-size:14px;font-weight:700}
"""


def boton_principal(n: Negocio, texto: str | None = None) -> str:
    texto = e(texto or n.sector.accion)
    if n.tel_href:
        return f'<a class="btn" href="tel:{e(n.tel_href)}">{icono("telefono")}{texto}</a>'
    return f'<a class="btn" href="#contacto">{texto}</a>'


def boton_whatsapp(n: Negocio, texto: str = 'WhatsApp', mensaje: str = '', clase: str = 'btn sec') -> str:
    enlace = n.enlace_whatsapp(mensaje)
    return f'<a class="{clase}" href="{e(enlace)}">{WHATSAPP}{e(texto)}</a>' if enlace else ''


def botones(n: Negocio) -> str:
    return f'<div class="acciones">{boton_principal(n)}{boton_whatsapp(n)}</div>'


def encabezado(antetitulo: str, titulo: str, sub: str = '') -> str:
    pie = f'<p class="sub">{e(sub)}</p>' if sub else ''
    return f'<p class="antetitulo">{e(antetitulo)}</p><h2>{e(titulo)}</h2>{pie}'


def foto(etiqueta: str, clase: str = '') -> str:
    return (f'<figure class="foto {clase}" role="img" aria-label="Hueco para foto: {e(etiqueta)}">'
            f'{icono("camara")}<figcaption>{e(etiqueta)}</figcaption></figure>')

"""Huecos para las fotos del negocio: la misma galería en todos los sectores."""
from ..datos import Negocio
from .ui import encabezado, foto

CSS = """
.fotos{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
"""


def render(n: Negocio, textos: dict) -> str:
    s = n.sector
    fotos = ''.join(foto(g) for g in s.galeria)
    return f"""<section class="bloque" id="trabajos"><div class="contenedor">
{encabezado('En imágenes', s.titulo_galeria, 'Aquí irán vuestras fotos: el local, el equipo y vuestro trabajo.')}
<div class="fotos">{fotos}</div>
</div></section>"""

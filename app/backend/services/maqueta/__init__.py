"""Maqueta de web para enseñar a un negocio (guía: .claude/skills/maquetas/SKILL.md).

    datos.py        datos reales del lead, ya limpios
    textos.py       eslogan, servicios y ventajas (IA, con respaldo escrito a mano)
    sectores/       un módulo por sector: colores, textos, pasos y preguntas
    componentes/    un módulo por sección, con su HTML y su CSS
    pagina.py       el modelo único: secciones y orden, iguales para todos
    archivos.py     guardado y enlace público no adivinable

Siempre lleva la franja "no es su web oficial" y `noindex`.
"""
from pathlib import Path

from .archivos import guardar, nombre_publico
from .datos import negocio_de, prueba_social, whatsapp_de
from .pagina import componer
from .textos import textos_para

__all__ = ['generar_maqueta', 'nombre_publico', 'prueba_social', 'renderizar', 'whatsapp_de']


def renderizar(lead: dict, textos: dict | None = None) -> str:
    """HTML completo de la maqueta. `textos` permite saltarse la IA (tests, vista previa)."""
    negocio = negocio_de(lead)
    return componer(negocio, textos or textos_para(negocio))


def generar_maqueta(lead: dict, lead_id: int, maquetas_dir: Path,
                    publicar_en: Path | None = None, secreto_file: Path | None = None) -> str:
    """Genera la maqueta en `maquetas_dir` (y su copia publicable) y devuelve el nombre del archivo."""
    return guardar(renderizar(lead), negocio_de(lead).nombre, lead_id, maquetas_dir, publicar_en, secreto_file)

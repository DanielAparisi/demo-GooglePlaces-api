"""Qué define a un sector. Añadir uno = un módulo como estos y registrarlo en __init__.py."""
from dataclasses import dataclass


def item(titulo: str, texto: str, icono: str) -> dict:
    return {'titulo': titulo, 'texto': texto, 'icono': icono}


@dataclass(frozen=True)
class Sector:
    clave: str
    etiqueta: str                 # vacía → se usa la categoría de Google
    descripcion_ia: str
    colores: dict                 # variables CSS
    accion: str                   # texto del botón principal
    usted: bool
    ilustracion: str              # dibujo de la cabecera (componentes/ilustraciones.py)
    eslogan: str
    intro: str                    # admite {ciudad}
    servicios: list
    ventajas: list
    pasos: list                   # (título, texto): cómo se trabaja
    preguntas: list               # (pregunta, respuesta): sin datos que haya que verificar
    galeria: list
    titulo_galeria: str = 'Conócenos'
    titulo_servicios: str = 'Servicios'

    @property
    def iconos(self) -> list:
        return [s['icono'] for s in self.servicios]

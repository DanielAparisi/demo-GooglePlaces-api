"""Registro de sectores."""
from core.domain import sector_de

from .base import Sector
from .fisioterapia import FISIOTERAPIA
from .generico import GENERICO
from .reformas import REFORMAS
from .taller import TALLER

SECTORES = {s.clave: s for s in (REFORMAS, TALLER, FISIOTERAPIA, GENERICO)}


def sector_para(lead: dict) -> Sector:
    return SECTORES.get(sector_de(lead), GENERICO)

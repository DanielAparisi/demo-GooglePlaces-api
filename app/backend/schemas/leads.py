from pydantic import BaseModel


class SelectRequest(BaseModel):
    ids: list[int]
    selected: bool


class SelectAllRequest(BaseModel):
    selected: bool


class LlamadaRequest(BaseModel):
    estado: str


class LeadNuevoRequest(BaseModel):
    """Alta manual de un lead (Milanuncios, un negocio que ves por la calle…)."""
    nombre: str
    telefono: str
    ciudad: str
    sector: str = 'Negocio'
    fuente: str = 'manual'
    email: str = ''
    nota: str = ''

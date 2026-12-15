from fastapi import APIRouter, Depends

from deps import get_semana_service
from services.semana import SemanaService

router = APIRouter(prefix='/api', tags=['semana'])


@router.get('/semana')
def semana(service: SemanaService = Depends(get_semana_service)):
    return service.resumen()

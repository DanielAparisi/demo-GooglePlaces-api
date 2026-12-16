"""Casos de uso sobre la lista de leads: listado, selección y llamadas."""
import re
from datetime import date
from pathlib import Path
from typing import Callable

import pandas as pd

from core.domain import cargar_pesos, limpiar_dato, puntuar, sector_de, telefono_canonico, tipo_telefono
from core.errors import BadRequestError, ConflictError
from repositories.leads import LeadsRepository, selected_mask
from repositories.logs import SendLogsRepository

ESTADOS_LLAMADA = {'', 'No contesta', 'Interesado', 'No interesado'}
FUENTES = {'manual', 'milanuncios', 'calle', 'paginas_amarillas', 'recomendacion', 'otro'}


class LeadsService:
    def __init__(self, repo: LeadsRepository, logs: SendLogsRepository, pesos_file: Path,
                 url_maqueta: Callable[[str], str | None] = lambda _: None):
        self.repo = repo
        self.logs = logs
        self.pesos_file = pesos_file
        self.url_maqueta = url_maqueta  # enlace público de la maqueta, si está publicada

    def listar(self) -> list[dict]:
        df = self.repo.read()
        ya_enviados = self.logs.emails_enviados()
        df['email_enviado'] = df['Email'].apply(lambda e: bool(e and e.strip() in ya_enviados))
        df['sector'] = df.apply(lambda r: sector_de(r.to_dict()) or '', axis=1)
        df = df.where(pd.notnull(df), None)
        registros = df.reset_index().rename(columns={'index': 'id'}).to_dict(orient='records')
        pesos = cargar_pesos(self.pesos_file)
        respuestas = self._respuestas_por_telefono()
        for r in registros:
            # Se calcula al vuelo: cambia cuando el enriquecido añade email o redes o se recalibra.
            o = puntuar(r, pesos)
            r.update(oportunidad=o['puntuacion'], oportunidad_nivel=o['nivel'], oportunidad_motivos=o['motivos'])
            r['Fuente'] = r.get('Fuente') or 'google'   # los anteriores a la columna salen de Google
            r['respuesta'] = respuestas.get(telefono_canonico(r.get('Teléfono')))
            r['maqueta_publica'] = self.url_maqueta(r['Maqueta']) if r.get('Maqueta') else None
        return registros[::-1]  # los más recientes primero

    def _respuestas_por_telefono(self) -> dict[str, dict]:
        """Última respuesta de WhatsApp de cada número. Una baja pesa más que lo que diga después."""
        ultimas: dict[str, dict] = {}
        for r in sorted(self.logs.respuestas(), key=lambda r: str(r.get('fecha', ''))):
            numero = telefono_canonico(r.get('telefono'))
            if numero:
                baja = bool(r.get('baja')) or ultimas.get(numero, {}).get('baja', False)
                ultimas[numero] = {'fecha': r.get('fecha', ''), 'texto': r.get('texto', ''), 'baja': baja}
        return ultimas

    def seleccionar(self, ids: list[int], selected: bool) -> None:
        with self.repo.edit() as df:
            for idx in ids:
                if idx in df.index:
                    df.at[idx, 'selected'] = str(selected)

    def seleccionar_todos(self, selected: bool) -> None:
        with self.repo.edit() as df:
            df['selected'] = str(selected)

    def seleccionar_sin_email_previo(self) -> int:
        """Marca solo los leads con email al que nunca se ha escrito. Devuelve cuántos."""
        ya_enviados = self.logs.emails_enviados()
        with self.repo.edit() as df:
            df['selected'] = df['Email'].apply(
                lambda e: str(bool(e and e.strip() and e.strip() not in ya_enviados))
            )
            return int(selected_mask(df).sum())

    def actualizar_llamada(self, lead_id: int, estado: str) -> None:
        if estado not in ESTADOS_LLAMADA:
            raise BadRequestError('Estado de llamada no válido')
        self.repo.set_fields(
            lead_id,
            **{'Llamada': estado, 'Fecha llamada': date.today().isoformat() if estado else ''},
        )

    def crear(self, *, nombre: str, telefono: str, ciudad: str, sector: str = 'Negocio',
              fuente: str = 'manual', email: str = '', nota: str = '') -> dict:
        """Alta manual. Rechaza datos inválidos y negocios que ya están (mismo teléfono)."""
        nombre, ciudad, sector = limpiar_dato(nombre), limpiar_dato(ciudad, 60), limpiar_dato(sector, 40) or 'Negocio'
        email, nota, telefono = email.strip(), limpiar_dato(nota, 500), telefono.strip()
        if not nombre:
            raise BadRequestError('Falta el nombre del negocio')
        if not ciudad:
            raise BadRequestError('Falta la ciudad')
        canonico = telefono_canonico(telefono)
        if len(canonico) != 11 or not canonico.startswith('34'):
            raise BadRequestError('El teléfono debe ser español de 9 dígitos (por ejemplo 612 34 56 78)')
        if email and not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            raise BadRequestError('El email no es válido')
        if fuente not in FUENTES:
            raise BadRequestError('Fuente no válida')

        with self.repo.edit() as df:
            repetido = df[df['Teléfono'].map(telefono_canonico) == canonico]
            if not repetido.empty:
                raise ConflictError(f"Ya existe: {repetido.iloc[0]['Nombre del negocio']} tiene ese teléfono")
            lead_id = int(df.index.max()) + 1 if len(df) else 0
            fila = {col: '' for col in df.columns}
            fila.update({
                'Nombre del negocio': nombre, 'Email': email, 'Categoría': sector,
                'Ubicación': f'{ciudad}, España',          # ciudad_de() toma la penúltima parte
                'Teléfono': telefono, 'Tipo teléfono': tipo_telefono(telefono),
                'selected': 'False', 'Fuente': fuente, 'Nota': nota,
            })
            df.loc[lead_id] = pd.Series(fila)
        return {'id': lead_id, 'Nombre del negocio': nombre, 'Tipo teléfono': tipo_telefono(telefono)}

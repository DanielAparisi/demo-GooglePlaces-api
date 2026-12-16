"""Copia de seguridad de los datos que no están en git.

    python -m comun.copias                              → crea la copia de hoy
    python -m comun.copias --listar                     → copias disponibles
    python -m comun.copias --restaurar FICHERO --en DIR → la extrae en una carpeta

Hay una copia por día y se conservan las 14 últimas. Se guardan fuera del proyecto
(`~/.local/share/leads-copias`, o `COPIAS_DIR`): así no se pierden al borrar o reclonar el
repositorio. Protege de borrados y ficheros corruptos, no de que se estropee el disco: para
eso apunta COPIAS_DIR a otro disco o a una carpeta sincronizada. El `.env` (claves) y la
sesión de WhatsApp no se copian.
"""
import argparse
import os
import sys
import tarfile
from datetime import date
from pathlib import Path

from comun import entorno, leads_csv, rutas  # noqa: F401  (entorno carga el .env: COPIAS_DIR)

CONSERVAR = 14
PATRON = 'leads-????-??-??.tar.gz'
FICHEROS = (
    'Leads Google Maps.csv', 'bajas.txt', 'whatsapp_log.json', 'email_log.json', 'instagram_log.json',
    'entregas.json', 'pesos_oportunidad.json', '.maquetas_secret', 'listas',
    'app/scraper-python/usage.json', 'app/scraper-python/search_state.json',
)


def carpeta_copias() -> Path:
    return Path(os.environ.get('COPIAS_DIR') or Path.home() / '.local' / 'share' / 'leads-copias').expanduser()


def listar(destino: Path | None = None) -> list[Path]:
    return sorted((destino or carpeta_copias()).glob(PATRON))


def crear(raiz: Path | None = None, destino: Path | None = None, hoy: date | None = None,
          conservar: int = CONSERVAR) -> Path | None:
    """Crea (o rehace) la copia del día. Devuelve None si no hay nada que copiar."""
    raiz = raiz or rutas.ROOT
    destino = destino or carpeta_copias()
    existentes = [n for n in FICHEROS if (raiz / n).exists()]
    if not existentes:
        return None  # sin datos no se crea nada: no hay que desplazar copias buenas
    destino.mkdir(parents=True, exist_ok=True, mode=0o700)
    archivo = destino / f'leads-{(hoy or date.today()).isoformat()}.tar.gz'
    temporal = destino / f'.{archivo.name}.tmp'
    csv = raiz / 'Leads Google Maps.csv'
    try:
        with open(temporal, 'wb', opener=lambda ruta, flags: os.open(ruta, flags, 0o600)) as f:
            with tarfile.open(fileobj=f, mode='w:gz') as tar, leads_csv.bloqueo(csv):
                for nombre in existentes:
                    tar.add(raiz / nombre, arcname=nombre)
        os.replace(temporal, archivo)
    finally:
        temporal.unlink(missing_ok=True)
    for vieja in listar(destino)[:-conservar]:
        vieja.unlink()
    return archivo


def restaurar(archivo: Path, en: Path) -> list[str]:
    """Extrae una copia en `en`. No pisa nada: la carpeta debe estar vacía o no existir."""
    if en.exists() and any(en.iterdir()):
        raise FileExistsError(f'{en} no está vacía')
    en.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tarfile.open(archivo, 'r:gz') as tar:
        tar.extractall(en, filter='data')
        return tar.getnames()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--listar', action='store_true')
    p.add_argument('--restaurar', type=Path, metavar='FICHERO')
    p.add_argument('--en', type=Path, metavar='DIR', help='carpeta donde restaurar')
    args = p.parse_args(argv)
    if args.listar:
        for c in listar():
            print(f'{c}  ({c.stat().st_size // 1024} KB)')
        return 0
    if args.restaurar:
        if not args.en:
            p.error('--restaurar necesita --en DIR')
        print('\n'.join(restaurar(args.restaurar, args.en)))
        print(f'Restaurado en {args.en}. Copia a mano lo que necesites al proyecto.')
        return 0
    archivo = crear()
    print(f'Copia guardada en {archivo}' if archivo else 'No hay datos que copiar.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

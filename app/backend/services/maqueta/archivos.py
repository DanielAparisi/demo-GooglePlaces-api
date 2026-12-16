"""Guardado de la maqueta y de su copia publicable."""
import hashlib
import hmac
import re
import secrets
import unicodedata
from pathlib import Path

def slug(texto: str) -> str:
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', texto.lower()).strip('-')[:50] or 'negocio'


def _secreto(ruta: Path) -> bytes:
    """Clave local para los códigos de las URLs públicas (se crea la primera vez)."""
    if not ruta.exists():
        ruta.write_text(secrets.token_hex(32), encoding='utf-8')
        ruta.chmod(0o600)
    return ruta.read_text(encoding='utf-8').strip().encode()


def nombre_publico(archivo: str, secreto_file: Path) -> str:
    """'taller-pepe-12.html' → 'taller-pepe-3f9a1c0b7e2d.html': estable y no adivinable."""
    codigo = hmac.new(_secreto(secreto_file), archivo.encode(), hashlib.sha256).hexdigest()[:12]
    base = re.sub(r'-\d+\.html$', '', archivo)
    return f'{base}-{codigo}.html'



def guardar(pagina: str, nombre: str, lead_id: int, maquetas_dir: Path,
            publicar_en: Path | None = None, secreto_file: Path | None = None) -> str:
    """Escribe la maqueta (y la copia publicable) y devuelve el nombre del archivo."""
    archivo = f'{slug(nombre)}-{lead_id}.html'
    maquetas_dir.mkdir(parents=True, exist_ok=True)
    (maquetas_dir / archivo).write_text(pagina, encoding='utf-8')
    if publicar_en is not None and secreto_file is not None:
        publicar_en.mkdir(parents=True, exist_ok=True)
        (publicar_en / nombre_publico(archivo, secreto_file)).write_text(pagina, encoding='utf-8')
    return archivo

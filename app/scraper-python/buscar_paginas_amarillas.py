"""Segunda fuente de leads: negocios sin web en Páginas Amarillas (Región de Murcia).

    python buscar_paginas_amarillas.py                          → sector y municipio al azar
    python buscar_paginas_amarillas.py --sector taller --zona Cieza
    python buscar_paginas_amarillas.py --simular                → enseña lo que saldría sin guardar

Cada página es 1 petición de scrape.do. Se descartan los que anuncian web propia, los de fuera
de Murcia, los que no tienen teléfono y los que ya están en el CSV (mismo teléfono, vengan de
donde vengan). Páginas Amarillas no publica reseñas: esos leads puntúan sin ellas. Sus
condiciones de uso restringen la extracción automática: úsalo con poco volumen.
"""
import argparse
import random
import re
import sys
import unicodedata
from html.parser import HTMLParser

import requests

import script
from comun import leads_csv, rutas
from comun.dominio import limpiar_dato, tipo_telefono
from comun.entorno import requerir
from comun.ficheros import guardar_json
from comun.oportunidad import necesita_web

# nombre corto → (actividad en la URL de Páginas Amarillas, categoría con la que se guarda)
SECTORES = {
    'reformas':     ('reformas', 'Reformas'),
    'taller':       ('talleres-mecanicos', 'Taller mecánico'),
    'fisioterapia': ('fisioterapeutas', 'Fisioterapia'),
    'electricista': ('electricistas', 'Electricista'),
    'fontanero':    ('fontaneros', 'Fontanería'),
    'cerrajero':    ('cerrajeros', 'Cerrajería'),
    'carpinteria':  ('carpinterias', 'Carpintería'),
    'peluqueria':   ('peluquerias', 'Peluquería'),
}
ZONAS = [z for z in script.ZONAS if ',' not in z]  # solo municipios: PA no entiende pedanías
CAMPOS = {'name', 'telephone', 'streetAddress', 'postalCode', 'addressLocality'}


class _Fichas(HTMLParser):
    """Extrae cada ficha del listado a partir de sus microdatos (schema.org)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fichas, self._campo = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        clases = (a.get('class') or '').split()
        if tag == 'div' and 'listado-item' in clases:
            self.fichas.append({})
        elif self.fichas:
            if a.get('itemprop') in CAMPOS:
                self._campo = a['itemprop']
            if tag == 'a' and 'web' in clases and a.get('href'):
                self.fichas[-1]['web'] = a['href']

    def handle_data(self, data):
        if self._campo and data.strip():
            self.fichas[-1].setdefault(self._campo, data.strip())  # el primer valor gana
            self._campo = None


def extraer(html: str) -> list[dict]:
    parser = _Fichas()
    parser.feed(html or '')
    return parser.fichas


def fila_lead(ficha: dict, categoria: str) -> dict | None:
    nombre = limpiar_dato(ficha.get('name'))
    telefono = re.sub(r'\D', '', ficha.get('telephone', ''))
    cp = ficha.get('postalCode', '')
    if not nombre or len(telefono) != 9 or not cp.startswith('30') or not necesita_web(ficha.get('web')):
        return None
    partes = (ficha.get('streetAddress', ''), f"{cp} {ficha.get('addressLocality', '')}", 'Murcia', 'Spain')
    return {
        'Nombre del negocio': nombre, 'Email': '', 'Categoría': categoria,
        'Ubicación': ', '.join(limpiar_dato(p) for p in partes if p.strip()),
        'Teléfono': telefono, 'Tipo teléfono': tipo_telefono(telefono),
        'Web actual': ficha.get('web', ''), 'Fuente': 'paginas_amarillas',
    }


def _slug(texto: str) -> str:
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', texto).strip('-')


def url_busqueda(actividad: str, zona: str, pagina: int = 1) -> str:
    return (f'https://www.paginasamarillas.es/search/{actividad}/all-ma/murcia/all-is/'
            f'{_slug(zona)}/all-ba/all-pu/all-nc/{pagina}')


def descargar(url: str, token: str) -> str:
    r = requests.get('https://api.scrape.do/', params={'token': token, 'url': url}, timeout=90)
    r.raise_for_status()
    return r.text


def elegir(estado: dict, sector: str | None, zona: str | None, rng=random) -> tuple[str, str]:
    combinaciones = [(s, z) for s in ([sector] if sector else SECTORES) for z in ([zona] if zona else ZONAS)]
    libres = [c for c in combinaciones if f'PA {c[0]} en {c[1]}' not in estado['hechas']]
    return rng.choice(libres or combinaciones)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--sector', choices=SECTORES)
    p.add_argument('--zona', help='municipio de Murcia')
    p.add_argument('--paginas', type=int, default=1, choices=range(1, 4))
    p.add_argument('--simular', action='store_true', help='no guarda nada (la petición sí se gasta)')
    args = p.parse_args(argv)

    token = requerir('SCRAPEDO_TOKEN')
    estado = script.cargar_estado()
    sector, zona = elegir(estado, args.sector, args.zona)
    actividad, categoria = SECTORES[sector]
    print(f"Páginas Amarillas: '{actividad}' en {zona}")

    fichas = []
    for pagina in range(1, args.paginas + 1):
        try:
            nuevas = extraer(descargar(url_busqueda(actividad, zona, pagina), token))
        except requests.RequestException as e:
            # Sin str(e): incluye la URL de scrape.do con el token.
            codigo = getattr(e.response, 'status_code', None)
            print(f'⚠ No se pudo descargar la página {pagina} ({codigo or type(e).__name__}).')
            if pagina == 1:
                return 1
            break
        if not nuevas:
            break
        fichas += nuevas

    filas = [f for ficha in fichas if (f := fila_lead(ficha, categoria))]
    if args.simular:
        for f in filas:
            print(f"  {f['Tipo teléfono']:<5} {f['Teléfono']}  {f['Nombre del negocio']}")
        print(f'{len(fichas)} fichas, {len(filas)} sin web en Murcia. Modo --simular: no se ha guardado.')
        return 0

    nuevos = leads_csv.anadir(filas, script.COLUMNAS)
    estado['hechas'].append(f'PA {sector} en {zona}')
    guardar_json(rutas.SEARCH_STATE_FILE, estado)
    moviles = sum(f['Tipo teléfono'] == 'Móvil' for f in filas)
    print(f'  → {len(fichas)} fichas, {len(filas)} sin web ({moviles} con móvil), {nuevos} nuevos.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

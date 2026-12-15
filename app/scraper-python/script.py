"""Busca negocios sin web en Google Places y los añade al CSV de leads.

    python script.py               → una búsqueda nueva (sector + municipio al azar, cuenta para el límite diario)
    python script.py --metricas    → qué sectores y zonas están dando leads (no gasta búsquedas)

Usa Text Search de Places API (New): la propia búsqueda trae teléfono, web, reseñas, horario y
estado, así que no hace falta pedir detalles negocio a negocio. Se piden hasta 3 páginas
(60 negocios) por búsqueda. Si una página falla, se guarda lo encontrado en las anteriores.
"""
import argparse
import json
import random
import sys
from datetime import date

import requests

from comun import leads_csv
from comun.dominio import tipo_telefono
from comun.oportunidad import cargar_pesos, necesita_web, puntuar
from comun.ficheros import guardar_json
from comun import rutas
from comun.entorno import requerir

LIMITE_DIARIO = 10
URL_TEXTSEARCH = 'https://places.googleapis.com/v1/places:searchText'
MAX_PAGINAS = 3   # Google da como mucho 60 resultados (3 páginas de 20) por búsqueda
# Google cobra cada página según el campo más caro pedido (aquí, teléfono y web: SKU Enterprise).
# Los demás campos de la máscara no encarecen la petición.
CAMPOS = ','.join(f'places.{c}' for c in (
    'id', 'displayName', 'formattedAddress', 'nationalPhoneNumber', 'websiteUri', 'rating',
    'userRatingCount', 'businessStatus', 'regularOpeningHours', 'photos',
)) + ',nextPageToken'
COLUMNAS = ['Nombre del negocio', 'Email', 'Categoría', 'Ubicación', 'Teléfono', 'Tipo teléfono',
            'Web actual', 'Reseñas', 'Valoración', 'Horario', 'Fotos', 'Estado negocio', 'Fuente']

# Búsqueda en Google Maps → categoría con la que se guarda el lead. Google suele
# devolver tipos genéricos ("establishment"), así que el sector buscado es más fiable.
TIPOS_NEGOCIO = {
    'empresa de reformas': 'Reformas',         # ticket muy alto, muchos autónomos sin web
    'taller mecánico':     'Taller mecánico',  # clientes recurrentes y mucha búsqueda local
    'fisioterapia':        'Fisioterapia',     # la reserva online es un argumento de venta claro
    # Oficios y comercios de barrio: a menudo sin web o con solo un Facebook
    'electricista':        'Electricista',
    'fontanero':           'Fontanería',
    'cerrajero':           'Cerrajería',
    'carpintería':         'Carpintería',
    'pintor':              'Pintor',
    'cristalería':         'Cristalería',
    'peluquería':          'Peluquería',
    'centro de estética':  'Estética',
    'autoescuela':         'Autoescuela',
    'academia de repaso':  'Academia',
}

# Peso de cada sector al elegir la búsqueda. Talleres y fisios han dado más leads sin web
# (5 y 3 en 2 búsquedas cada uno; reformas, 3 en 5). Los nuevos empiezan en 1: ajústalos
# con `python script.py --metricas` cuando haya un par de semanas de datos.
PESOS = {tipo: 1 for tipo in TIPOS_NEGOCIO} | {
    'taller mecánico': 2,
    'fisioterapia':    2,
}

# Municipios y barrios a los que se puede ir en coche con la maqueta en el móvil.
# Fuera de las ciudades grandes hay más negocios sin web y menos agencias llamando.
# Las pedanías llevan el municipio detrás para que Google no las confunda.
ZONAS = [
    # Región de Murcia
    'Molina de Segura', 'Alcantarilla', 'Lorca', 'Cieza', 'Yecla', 'Jumilla', 'Torre Pacheco',
    'San Javier', 'San Pedro del Pinatar', 'Águilas', 'Mazarrón', 'Totana', 'Caravaca de la Cruz',
    'Las Torres de Cotillas', 'Alhama de Murcia', 'Archena', 'Mula', 'Santomera', 'Los Alcázares',
    'La Unión',
    # Barrios y pedanías de Murcia y Cartagena
    'El Palmar, Murcia', 'Espinardo, Murcia', 'Puente Tocinos, Murcia', 'Beniaján, Murcia',
    'El Ranero, Murcia', 'Santiago el Mayor, Murcia', 'Los Dolores, Cartagena',
    'San Antonio Abad, Cartagena', 'Barrio Peral, Cartagena',
]


class PlacesError(Exception):
    """La API de Places ha rechazado la petición (clave, cuota, petición inválida...)."""


# ── Límite diario y estado ────────────────────────────────────────────────────

def _leer_json(ruta, por_defecto):
    return json.loads(ruta.read_text()) if ruta.exists() else por_defecto


def consumir_busqueda_diaria(ruta=None, hoy=None):
    """Cuenta una búsqueda. Devuelve False si ya se alcanzó el límite del día."""
    ruta = ruta or rutas.USAGE_FILE
    hoy = str(hoy or date.today())
    uso = _leer_json(ruta, {'fecha': '', 'contador': 0})
    if uso['fecha'] != hoy:
        uso = {'fecha': hoy, 'contador': 0}
    if uso['contador'] >= LIMITE_DIARIO:
        print(f"Límite diario de {LIMITE_DIARIO} búsquedas alcanzado. Vuelve mañana.")
        return False
    uso['contador'] += 1
    guardar_json(ruta, uso)
    print(f"Búsqueda {uso['contador']}/{LIMITE_DIARIO} del día.")
    return True


def cargar_estado(ruta=None):
    ruta = ruta or rutas.SEARCH_STATE_FILE
    estado = _leer_json(ruta, {})
    # La cola de place_ids era de la API antigua (un detalle por negocio): ya no hace falta.
    for obsoleta in ('place_ids_pendientes', 'tipo', 'busqueda', 'next_page_token', 'pagina'):
        estado.pop(obsoleta, None)
    estado.setdefault('hechas', [])
    estado.setdefault('metricas', [])
    return estado


def elegir_busqueda(estado, rng=random):
    """Sector (según PESOS) + zona al azar que no se haya buscado ya; si se agotan, vuelve a empezar."""
    combinaciones = [(t, z) for t in TIPOS_NEGOCIO for z in ZONAS]
    libres = [tz for tz in combinaciones if f'{tz[0]} en {tz[1]}' not in estado['hechas']]
    if not libres:
        estado['hechas'] = []
        libres = combinaciones
    return rng.choices(libres, weights=[PESOS[t] for t, _ in libres])[0]


# ── API de Google Places ──────────────────────────────────────────────────────

def _pedir_pagina(query, api_key, page_token=None):
    cuerpo = {'textQuery': query, 'regionCode': 'ES', 'pageSize': 20}
    if page_token:
        cuerpo['pageToken'] = page_token
    resp = requests.post(URL_TEXTSEARCH, json=cuerpo, timeout=30,
                         headers={'X-Goog-Api-Key': api_key, 'X-Goog-FieldMask': CAMPOS})
    data = resp.json()
    if resp.status_code != 200 or 'error' in data:
        error = data.get('error', {})
        raise PlacesError(f"{error.get('status', resp.status_code)}: {error.get('message', 'sin detalle')}")
    return data


def buscar(query, api_key, max_paginas=MAX_PAGINAS):
    """Devuelve (negocios encontrados, error o None). Si una página falla, se queda con las anteriores."""
    negocios, token = [], None
    for pagina in range(max_paginas):
        try:
            data = _pedir_pagina(query, api_key, token)
        except (PlacesError, requests.RequestException, ValueError) as e:
            if pagina == 0:
                raise PlacesError(str(e)) from e
            return negocios, e
        negocios += data.get('places', [])
        token = data.get('nextPageToken')
        if not token:
            break
    return negocios, None


def fila_lead(negocio, categoria):
    """Lead para el CSV, o None si el negocio ya tiene web propia, está cerrado o le faltan datos.

    Una "web" que es solo Facebook, Instagram, un directorio o un enlace corto no cuenta
    como web: ese negocio sigue necesitando una y entra como lead.
    """
    nombre = (negocio.get('displayName') or {}).get('text')
    if not nombre or not necesita_web(negocio.get('websiteUri')):
        return None
    if negocio.get('businessStatus') in ('CLOSED_PERMANENTLY', 'CLOSED_TEMPORARILY'):
        return None
    telefono = negocio.get('nationalPhoneNumber', '')
    return {
        'Nombre del negocio': nombre,
        'Email': '',
        'Categoría': categoria,
        'Ubicación': negocio.get('formattedAddress', ''),
        'Teléfono': telefono,
        'Tipo teléfono': tipo_telefono(telefono),
        'Web actual': negocio.get('websiteUri', ''),
        # Places omite los campos sin datos: sin reseñas = 0 reseñas, no "desconocido"
        'Reseñas': str(negocio.get('userRatingCount', 0)),
        'Valoración': str(negocio.get('rating', '')),
        'Horario': str(bool(negocio.get('regularOpeningHours'))),
        'Fotos': str(len(negocio.get('photos') or [])),
        'Estado negocio': negocio.get('businessStatus', ''),
        'Fuente': 'google',
    }


# ── Métricas ──────────────────────────────────────────────────────────────────

def resumen_metricas(metricas, clave):
    """{sector o zona: {'busquedas', 'resultados', 'sin_web', 'con_movil', 'nuevos'}}, de más a menos nuevos."""
    total = {}
    for m in metricas:
        t = total.setdefault(m[clave], {'busquedas': 0, 'resultados': 0, 'sin_web': 0, 'con_movil': 0, 'nuevos': 0})
        t['busquedas'] += 1
        for campo in ('resultados', 'sin_web', 'con_movil', 'nuevos'):
            t[campo] += m.get(campo, 0)
    return dict(sorted(total.items(), key=lambda kv: (-kv[1]['nuevos'] / kv[1]['busquedas'], kv[0])))


def imprimir_metricas(estado):
    if not estado['metricas']:
        print("Aún no hay métricas: se guardan a partir de la próxima búsqueda.")
        return
    for clave, titulo in (('tipo', 'Sector'), ('zona', 'Zona')):
        print(f"\n{titulo:<30} búsq.  revisados  sin web  móvil  nuevos  nuevos/búsq.")
        for nombre, t in resumen_metricas(estado['metricas'], clave).items():
            print(f"{nombre:<30} {t['busquedas']:>5}  {t['resultados']:>9}  {t['sin_web']:>7}  "
                  f"{t['con_movil']:>5}  {t['nuevos']:>6}  {t['nuevos'] / t['busquedas']:>12.1f}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--metricas', action='store_true', help='mostrar qué sectores y zonas rinden más')
    args = parser.parse_args(argv)

    estado = cargar_estado()
    if args.metricas:
        imprimir_metricas(estado)
        return 0

    api_key = requerir('GOOGLE_PLACES_API_KEY')
    if not consumir_busqueda_diaria():
        return 0
    tipo, zona = elegir_busqueda(estado)
    busqueda = f'{tipo} en {zona}'
    print(f"Búsqueda: '{busqueda}'")
    try:
        negocios, error = buscar(busqueda, api_key)
    except PlacesError as e:
        # No se marca como hecha: se podrá repetir cuando la API responda.
        print(f"⚠ La búsqueda ha fallado: {e}")
        if 'PERMISSION_DENIED' in str(e):
            print("  Activa «Places API (New)» en Google Cloud Console → APIs y servicios → Biblioteca, y si la\n"
                  "  clave tiene restricciones de API, añádela también en Credenciales.")
        return 1
    if error:
        print(f"⚠ Error de la API en una página siguiente ({error}). Se guarda lo encontrado hasta ahí.")

    categoria = TIPOS_NEGOCIO[tipo]
    resultados = [f for n in negocios if (f := fila_lead(n, categoria))]
    nuevos = leads_csv.anadir(resultados, COLUMNAS)

    con_movil = sum(r['Tipo teléfono'] == 'Móvil' for r in resultados)
    estado['hechas'].append(busqueda)
    estado['metricas'].append({
        'fecha': str(date.today()), 'tipo': tipo, 'zona': zona, 'resultados': len(negocios),
        'sin_web': len(resultados), 'con_movil': con_movil, 'nuevos': nuevos,
    })
    guardar_json(rutas.SEARCH_STATE_FILE, estado)

    print(f"  → {len(negocios)} negocios revisados, {len(resultados)} sin web ({con_movil} con móvil), "
          f"{nuevos} nuevos (el resto ya estaban).")
    # La puntuación no se guarda: el panel la recalcula con lo que añada el enriquecido.
    pesos = cargar_pesos(rutas.PESOS_FILE)
    for puntos, nombre in sorted(((puntuar(r, pesos)['puntuacion'], r['Nombre del negocio']) for r in resultados),
                                 reverse=True)[:5]:
        print(f"  ★ {puntos:>3}/100  {nombre}")
    print(f"Total acumulado en '{rutas.CSV_FILE.name}': {len(leads_csv.leer())} negocios.")
    fijos = [r['Nombre del negocio'] for r in resultados if r['Tipo teléfono'] == 'Fijo']
    if fijos:
        print(f"📞 {len(fijos)} con teléfono fijo (sin WhatsApp): están en 'Por llamar' del panel → {', '.join(fijos)}")
    return 1 if error else 0


if __name__ == '__main__':
    sys.exit(main())

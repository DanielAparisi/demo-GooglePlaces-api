import buscar_paginas_amarillas as pa
from comun.dominio import ciudad_de


def ficha(nombre, telefono='968 610 730', cp='30500', web=''):
    enlace = f'<a class="web" href="{web}">Web</a>' if web else ''
    return (f'<div class="listado-item item-ip"><h2><span itemprop="name">{nombre}</span></h2>{enlace}'
            f'<span itemprop="address"><span itemprop="streetAddress">Calle Sol 1 </span>'
            f'<span itemprop="postalCode">{cp}</span><span itemprop="addressLocality">Molina de Segura</span></span>'
            f'<span itemprop="telephone">{telefono}</span></div>')


def test_solo_entran_los_de_murcia_sin_web_y_con_telefono():
    html = (ficha('Taller &amp; Hijos') + ficha('Con web', web='https://conweb.test') + ficha('Solo facebook', web='https://facebook.com/x')
            + ficha('De Tarragona', cp='43800') + ficha('Sin teléfono', telefono=''))
    filas = [f for x in pa.extraer(html) if (f := pa.fila_lead(x, 'Taller mecánico'))]

    assert [f['Nombre del negocio'] for f in filas] == ['Taller & Hijos', 'Solo facebook']
    assert filas[0]['Teléfono'] == '968610730' and filas[0]['Fuente'] == 'paginas_amarillas'
    assert ciudad_de(filas[0]['Ubicación']) == 'Molina de Segura'


def test_url_y_eleccion_sin_repetir():
    assert pa.url_busqueda('fontaneros', 'Águilas').endswith('/fontaneros/all-ma/murcia/all-is/aguilas/all-ba/all-pu/all-nc/1')
    estado = {'hechas': [f'PA taller en {z}' for z in pa.ZONAS[1:]]}
    assert pa.elegir(estado, 'taller', None) == ('taller', pa.ZONAS[0])

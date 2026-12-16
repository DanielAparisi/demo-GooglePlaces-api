from .base import Sector, item

REFORMAS = Sector(
    clave='reformas',
    etiqueta='Reformas',
    descripcion_ia='empresa de reformas',
    colores={'acento': '#c2410c', 'acento-oscuro': '#9a3412', 'acento-suave': '#fff3e8', 'tinta': '#1c1917',
             'texto': '#44403c', 'fondo': '#fbfaf8', 'borde': '#e9e4dd', 'noche': '#1f1a17',
             'hero': '#1f1a17', 'hero-tinta': '#fffaf5', 'hero-texto': '#d8cfc7', 'brillo': '#fb923c'},
    accion='Pide presupuesto gratis',
    usted=False,
    ilustracion='casa',
    eslogan='Reformas que transforman tu casa',
    intro='Reformas integrales de viviendas y locales en {ciudad}: cocinas, baños y obra completa, '
          'con presupuesto sin compromiso y trato directo de principio a fin.',
    servicios=[
        item('Reformas integrales', 'Renovamos tu vivienda o local coordinando todos los gremios.', 'casa'),
        item('Cocinas', 'Cocinas funcionales, a tu medida y a tu presupuesto.', 'llave'),
        item('Baños', 'Cambio de bañera por plato de ducha, alicatados y baños completos.', 'gota'),
        item('Pintura y acabados', 'Pintura, pladur, suelos y los remates que dejan la obra perfecta.', 'rodillo'),
        item('Fontanería y electricidad', 'Instalaciones nuevas y renovación de las antiguas.', 'rayo'),
        item('Locales comerciales', 'Adaptamos tu local para que abras cuanto antes.', 'tienda'),
    ],
    ventajas=[
        item('Presupuesto sin compromiso', 'Vamos a ver la obra y te damos un precio cerrado.', 'check'),
        item('Un solo interlocutor', 'Hablas siempre con la misma persona de principio a fin.', 'persona'),
        item('Limpieza y plazos', 'Trabajamos ordenados y te decimos cuándo terminamos.', 'reloj'),
    ],
    pasos=[('Nos cuentas la idea', 'Por teléfono o WhatsApp, con unas fotos si quieres.'),
           ('Visita y presupuesto', 'Vemos el espacio, medimos y te pasamos el precio por escrito.'),
           ('Manos a la obra', 'Acordamos fechas y te vamos contando cómo avanza.')],
    preguntas=[('¿Cuánto cuesta reformar un baño o una cocina?',
                'Depende de los metros, los materiales y el estado actual. Vemos la obra y te damos el precio antes de empezar.'),
               ('¿Os encargáis de todos los gremios?',
                'Sí: albañilería, fontanería, electricidad y pintura, con una sola persona de contacto.'),
               ('¿Puedo enviar fotos antes de la visita?', 'Claro, nos ayudan a preparar el presupuesto.')],
    galeria=['Cocina', 'Baño', 'Reforma integral'],
    titulo_galeria='Nuestros trabajos',
)

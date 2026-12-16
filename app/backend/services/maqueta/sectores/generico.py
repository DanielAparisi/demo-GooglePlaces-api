from .base import Sector, item

GENERICO = Sector(
    clave='generico',
    etiqueta='',
    descripcion_ia='negocio local',
    colores={'acento': '#334155', 'acento-oscuro': '#1e293b', 'acento-suave': '#eef2f7', 'tinta': '#0f172a',
             'texto': '#475569', 'fondo': '#f8fafc', 'borde': '#e2e8f0', 'noche': '#0f172a',
             'hero': '#eef2f7', 'hero-tinta': '#0f172a', 'hero-texto': '#475569', 'brillo': '#64748b'},
    accion='Llámanos',
    usted=False,
    ilustracion='tienda',
    eslogan='Tu negocio de confianza en el barrio',
    intro='Estamos en {ciudad} para atenderte en persona, con trato cercano y sin complicaciones. '
          'Llámanos o escríbenos y te ayudamos.',
    servicios=[
        item('Atención personalizada', 'Te escuchamos y te aconsejamos según lo que necesitas.', 'persona'),
        item('Presupuesto sin compromiso', 'Pregúntanos sin compromiso y decide con calma.', 'check'),
        item('Cerca de ti', 'Estamos en {ciudad}, fácil de encontrar y de llegar.', 'pin'),
    ],
    ventajas=[
        item('Trato cercano', 'Te atiende siempre gente del barrio que conoce su oficio.', 'persona'),
        item('Respuesta rápida', 'Llámanos o escríbenos por WhatsApp y te contestamos.', 'chat'),
        item('Sin sorpresas', 'Te explicamos todo antes de empezar.', 'check'),
    ],
    pasos=[('Nos escribes', 'Cuéntanos qué necesitas por teléfono o WhatsApp.'),
           ('Te proponemos', 'Te explicamos las opciones y el precio.'),
           ('Lo hacemos', 'Quedamos en el día que mejor te venga.')],
    preguntas=[('¿Hace falta cita previa?', 'Escríbenos antes y te confirmamos cuándo venir.'),
               ('¿Cuánto cuesta?', 'Depende de lo que necesites. Te lo decimos antes de empezar.')],
    galeria=['El local', 'Nuestro trabajo', 'El equipo'],
)

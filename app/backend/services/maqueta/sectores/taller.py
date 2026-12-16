from .base import Sector, item

TALLER = Sector(
    clave='taller',
    etiqueta='Taller mecánico',
    descripcion_ia='taller mecánico de coches',
    colores={'acento': '#1d4ed8', 'acento-oscuro': '#1e3a8a', 'acento-suave': '#eaf1ff', 'tinta': '#0b1220',
             'texto': '#334155', 'fondo': '#f7f9fc', 'borde': '#e1e8f2', 'noche': '#0b1220',
             'hero': '#0b1220', 'hero-tinta': '#f8fbff', 'hero-texto': '#b9c6dd', 'brillo': '#60a5fa'},
    accion='Pide cita',
    usted=False,
    ilustracion='coche',
    eslogan='Tu coche, en buenas manos',
    intro='Taller mecánico en {ciudad}: mantenimiento, reparaciones y puesta a punto para la ITV, '
          'con diagnóstico claro antes de tocar nada y trato de confianza.',
    servicios=[
        item('Revisión y mantenimiento', 'Aceite, filtros y revisiones según el fabricante.', 'llave'),
        item('Pre-ITV', 'Revisamos tu coche para que pase la ITV a la primera.', 'escudo'),
        item('Frenos y suspensión', 'Pastillas, discos y amortiguadores para ir seguro.', 'coche'),
        item('Neumáticos', 'Cambio, equilibrado y alineado de ruedas.', 'neumatico'),
        item('Diagnosis', 'Detectamos la avería y te explicamos qué tiene antes de arreglarla.', 'rayo'),
        item('Aire acondicionado', 'Carga de gas y revisión del climatizador.', 'copo'),
    ],
    ventajas=[
        item('Te explicamos la avería', 'Sabes qué tiene tu coche y cuánto cuesta antes de empezar.', 'check'),
        item('Cita sin esperas', 'Reserva por teléfono o WhatsApp y trae el coche cuando te venga bien.', 'calendario'),
        item('Trato de confianza', 'Un taller de barrio donde siempre te atiende la misma gente.', 'persona'),
    ],
    pasos=[('Pides cita', 'Llamas o escribes y cuentas qué le pasa al coche.'),
           ('Revisamos y te avisamos', 'Te decimos la avería y el precio antes de tocar nada.'),
           ('Recoges el coche', 'Te explicamos lo que se ha hecho.')],
    preguntas=[('¿Me avisáis antes de reparar?', 'Sí: primero el diagnóstico y el precio, y decides tú.'),
               ('¿Trabajáis con todas las marcas?', 'Dinos marca y modelo y te confirmamos al momento.'),
               ('¿Puedo pedir cita por WhatsApp?', 'Sí, escríbenos con la matrícula y lo que notas.')],
    galeria=['El taller', 'Zona de trabajo', 'Nuestro equipo'],
    titulo_galeria='Nuestro taller',
)

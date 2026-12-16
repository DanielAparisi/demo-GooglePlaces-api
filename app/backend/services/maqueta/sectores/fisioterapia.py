from .base import Sector, item

FISIOTERAPIA = Sector(
    clave='fisioterapia',
    etiqueta='Fisioterapia',
    descripcion_ia='clínica de fisioterapia',
    colores={'acento': '#0f766e', 'acento-oscuro': '#115e59', 'acento-suave': '#e6f6f3', 'tinta': '#10312e',
             'texto': '#3f524f', 'fondo': '#f8fbfa', 'borde': '#dcebe7', 'noche': '#10312e',
             'hero': '#e6f6f3', 'hero-tinta': '#10312e', 'hero-texto': '#3f524f', 'brillo': '#14b8a6'},
    accion='Reserva tu cita',
    usted=True,
    ilustracion='movimiento',
    eslogan='Vuelva a moverse sin dolor',
    intro='Clínica de fisioterapia en {ciudad}. Valoramos su caso y le proponemos un tratamiento '
          'personalizado para que recupere su día a día.',
    servicios=[
        item('Fisioterapia deportiva', 'Prevención y recuperación de lesiones del deporte.', 'persona'),
        item('Dolor de espalda y cuello', 'Tratamiento de contracturas, lumbalgias y cervicalgias.', 'columna'),
        item('Rehabilitación de lesiones', 'Recuperación tras esguinces, fracturas u operaciones.', 'escudo'),
        item('Punción seca', 'Técnica para aliviar puntos de dolor muscular.', 'check'),
        item('Masaje terapéutico', 'Relaja la musculatura y mejora la movilidad.', 'corazon'),
        item('Suelo pélvico', 'Valoración y tratamiento con total discreción.', 'calendario'),
    ],
    ventajas=[
        item('Atención personalizada', 'Cada sesión se adapta a su caso y a su evolución.', 'persona'),
        item('Le explicamos el tratamiento', 'Sabe qué hacemos, por qué y cuántas sesiones calculamos.', 'check'),
        item('Cita cuando le viene bien', 'Reserve por teléfono o WhatsApp en el horario que prefiera.', 'calendario'),
    ],
    pasos=[('Valoración', 'Escuchamos qué le pasa y exploramos la zona para entender el origen del dolor.'),
           ('Tratamiento', 'Le proponemos un plan adaptado a usted.'),
           ('Seguimiento', 'Revisamos cómo evoluciona y le damos ejercicios para casa.')],
    preguntas=[('¿Qué debo llevar a la primera visita?', 'Ropa cómoda y, si los tiene, informes o pruebas recientes.'),
               ('¿Cuántas sesiones voy a necesitar?', 'Depende de cada caso. Tras la valoración le damos una estimación.'),
               ('¿Puedo cambiar una cita?', 'Sí, avísenos con antelación por teléfono o mensaje.')],
    galeria=['La consulta', 'Sala de tratamiento', 'Recepción'],
    titulo_galeria='Nuestra clínica',
    titulo_servicios='Tratamientos',
)

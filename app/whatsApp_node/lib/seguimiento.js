// Seguimiento: un segundo mensaje, y solo uno, a quien no ha contestado pasados unos días.
const { limpiarDato, numeroCanonico } = require('./dominio');
const { PIE_BAJA } = require('./mensaje');

const DIAS_ESPERA = 5;
const SEGUIMIENTOS_SEMANALES = 5;   // aparte de los 10 mensajes nuevos
const DIA_MS = 24 * 60 * 60 * 1000;

function mensajeSeguimiento(nombre) {
    const corto = limpiarDato(nombre).split(' - ')[0];
    return `Hola de nuevo, soy Daniel. Te escribí hace unos días sobre una web para ${corto}. ` +
        `Te he preparado una maqueta de cómo quedaría, con vuestro nombre y datos. ` +
        `¿Te la mando por aquí? Sin compromiso.\n\n${PIE_BAJA}`;
}

// Leads a los que ya escribimos hace ≥ DIAS_ESPERA días y que no han contestado, no han
// pedido la baja, no han recibido seguimiento y no están ya en una conversación (Llamada).
// Se devuelven como filas del CSV, con las más trabajadas (maqueta, guion) primero.
function candidatosSeguimiento(filas, log, bajas, ahora = new Date(), puntuar = () => 0) {
    const primero = new Map();      // número → fecha del primer mensaje
    const yaSeguido = new Set();
    for (const e of log.datos.enviados) {
        const n = numeroCanonico(e.telefono);
        if (!n) continue;
        if (e.tipo === 'seguimiento') yaSeguido.add(n);
        else if (!primero.has(n) || new Date(e.fecha) < primero.get(n)) primero.set(n, new Date(e.fecha));
    }
    const respondieron = log.numerosConRespuesta();
    const limite = ahora.getTime() - DIAS_ESPERA * DIA_MS;

    const vistos = new Set();
    return filas
        .map((fila, i) => ({ fila, i, n: numeroCanonico(fila['Teléfono']) }))
        .filter(({ fila, n }) => {
            if (!n || vistos.has(n) || !primero.has(n)) return false;
            vistos.add(n);
            return primero.get(n).getTime() <= limite
                && !yaSeguido.has(n) && !respondieron.has(n) && !bajas.has(n)
                && !String(fila['Llamada'] ?? '').trim();
        })
        .sort((a, b) => puntuar(b.fila) - puntuar(a.fila) || primero.get(a.n) - primero.get(b.n) || a.i - b.i)
        .map(({ fila }) => fila);
}

module.exports = { DIAS_ESPERA, SEGUIMIENTOS_SEMANALES, mensajeSeguimiento, candidatosSeguimiento };

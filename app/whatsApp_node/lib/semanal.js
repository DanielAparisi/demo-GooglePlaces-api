// Lote semanal: 10 mensajes a 10 negocios distintos cada semana (lunes a domingo).
//
// Es idempotente: calcula cuántos se han enviado ya esta semana y solo completa hasta el
// objetivo. Así el temporizador puede lanzarlo cada día laborable: el lunes envía los 10;
// si ese día falló (PC apagado, sesión de WhatsApp caducada…), el martes los completa.
const fs = require('fs');
const path = require('path');
const { execFile } = require('child_process');

const { escribirAtomico } = require('./ficheros');
const { numeroCanonico } = require('./dominio');
const { seleccionarPendientes } = require('./envios');
const { SEGUIMIENTOS_SEMANALES, candidatosSeguimiento } = require('./seguimiento');

const OBJETIVO_SEMANAL = 10;
// Pausa aleatoria entre mensajes: 10 mensajes a intervalos idénticos parecen un bot.
const PAUSA_MIN_MS = 40_000;
const PAUSA_MAX_MS = 90_000;

// Sectores en los que mejor se vende (ver docs/mejoras-scraping.md): van primero.
const SECTORES_PRIORITARIOS = /reform|taller|fisio|electric|fontan|cerraj|carpinter|pintor|cristaler|peluquer|est[eé]tica|autoescuela|academia/i;

// Lunes a las 00:00 (hora local) de la semana de `fecha`.
function inicioSemana(fecha = new Date()) {
    const d = new Date(fecha.getFullYear(), fecha.getMonth(), fecha.getDate());
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
    return d;
}

// Mensajes de esta semana de un tipo: 'inicial' (los 10 nuevos; los del log antiguo no tienen tipo) o 'seguimiento'.
function enviadosEstaSemana(log, ahora = new Date(), tipo = 'inicial') {
    const desde = inicioSemana(ahora).getTime();
    return log.datos.enviados.filter(e => (e.tipo ?? 'inicial') === tipo && new Date(e.fecha).getTime() >= desde).length;
}

function puntuacion(fila) {
    let p = 0;
    if (String(fila['Maqueta'] ?? '').trim()) p += 4;   // ya tiene la maqueta para enseñar
    if (String(fila['Guion'] ?? '').trim()) p += 2;
    if (SECTORES_PRIORITARIOS.test(`${fila['Categoría'] ?? ''} ${fila['Nombre del negocio'] ?? ''}`)) p += 1;
    return p;
}

// Los mejores candidatos primero; a igualdad, el orden del CSV. No toca los que ya se han
// llamado (columna Llamada con algo) para no pisar una conversación en curso.
function ordenarCandidatos(filas) {
    return filas
        .map((fila, i) => ({ fila, i }))
        .filter(({ fila }) => !String(fila['Llamada'] ?? '').trim())
        .sort((a, b) => puntuacion(b.fila) - puntuacion(a.fila) || a.i - b.i)
        .map(({ fila }) => fila);
}

const pausaAleatoria = () => PAUSA_MIN_MS + Math.random() * (PAUSA_MAX_MS - PAUSA_MIN_MS);
const dormir = ms => new Promise(resolve => setTimeout(resolve, ms));

// Recorre los candidatos hasta lograr `objetivo` envíos. Un número sin WhatsApp o un error
// no cuenta: se pasa al siguiente candidato. Redacta el mensaje justo antes de enviarlo.
async function enviarLote({ client, log, candidatos, objetivo, redactar, tipo = 'inicial', esperar = () => dormir(pausaAleatoria()), escribir = console.log }) {
    let enviados = 0;
    let fallidos = 0;
    for (const fila of candidatos) {
        if (enviados >= objetivo) break;
        const nombre = fila['Nombre del negocio'];
        const telefono = String(fila['Teléfono']).trim();
        const numero = numeroCanonico(telefono);
        escribir(`[${enviados + 1}/${objetivo}] ${nombre} (${telefono})`);
        try {
            const mensaje = await redactar(fila);
            const numberId = await client.getNumberId(numero);
            if (!numberId) throw new Error('El número no tiene WhatsApp');
            await client.sendMessage(numberId._serialized, mensaje);
            log.enviado({ nombre, telefono, chatId: `${numero}@c.us`, mensaje, tipo });
            enviados++;
            escribir('  Enviado');
            if (enviados < objetivo) await esperar();
        } catch (err) {
            fallidos++;
            log.fallido({ nombre, telefono, error: err.message });
            escribir(`  Error: ${err.message}`);
        }
    }
    return { enviados, fallidos };
}

// Qué toca enviar ahora: los mensajes nuevos que faltan hasta el objetivo semanal y los
// seguimientos que caben en su cupo (aparte de los 10).
function planificarSemana({ filas, log, bajas, ahora = new Date() }) {
    const hechos = enviadosEstaSemana(log, ahora);
    const candidatos = ordenarCandidatos(seleccionarPendientes(filas, {
        enviados: log.numerosEnviados(), bajas, soloSeleccionados: false,
    }));
    const cupoSeguimientos = Math.max(0, SEGUIMIENTOS_SEMANALES - enviadosEstaSemana(log, ahora, 'seguimiento'));
    const seguimientos = cupoSeguimientos > 0 ? candidatosSeguimiento(filas, log, bajas, ahora, puntuacion) : [];
    return { hechos, objetivo: Math.max(0, OBJETIVO_SEMANAL - hechos), candidatos, cupoSeguimientos, seguimientos };
}

// Estado de la última ejecución (para mirarlo de un vistazo) y aviso de escritorio.
function guardarEstado(ruta, estado) {
    fs.mkdirSync(path.dirname(ruta), { recursive: true });
    escribirAtomico(ruta, JSON.stringify({ ...estado, fecha: new Date().toISOString() }, null, 2));
}

function avisar(titulo, texto) {
    console.log(`🔔 ${titulo}: ${texto}`);
    try {
        execFile('notify-send', ['--app-name=Leads', titulo, texto], () => {});
    } catch { /* sin escritorio: basta con el log */ }
}

module.exports = {
    OBJETIVO_SEMANAL, planificarSemana, pausa: () => dormir(pausaAleatoria()), puntuacion, inicioSemana, enviadosEstaSemana, ordenarCandidatos, enviarLote, guardarEstado, avisar,
};

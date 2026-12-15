const { test, beforeEach } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const { LogEnvios, cargarBajas } = require('../lib/envios');
const { esBaja, anadirBaja, procesarMensaje } = require('../lib/respuestas');
const { candidatosSeguimiento, mensajeSeguimiento, DIAS_ESPERA } = require('../lib/seguimiento');
const { planificarSemana, resumenSemana, enviadosEstaSemana } = require('../lib/semanal');
const { PIE_BAJA } = require('../lib/mensaje');

let dir;
beforeEach(() => { dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wa-seg-')); });

const AHORA = new Date(2026, 11, 16, 10, 0);   // miércoles
const hace = dias => new Date(AHORA.getTime() - dias * 86_400_000).toISOString();
const fila = (nombre, telefono, extra = {}) => ({ 'Nombre del negocio': nombre, 'Teléfono': telefono, ...extra });

function logCon(datos) {
    const ruta = path.join(dir, 'log.json');
    fs.writeFileSync(ruta, JSON.stringify(datos));
    return new LogEnvios(ruta);
}

// ── Bajas ─────────────────────────────────────────────────────────────────────

test('detecta la baja en mensajes cortos, con tildes y mayúsculas, y no en frases largas', () => {
    for (const t of ['baja', 'BAJA', ' Baja por favor ', 'Stop', 'no me escribas más']) assert.equal(esBaja(t), true, t);
    for (const t of ['hola', 'me interesa, cuánto cuesta', 'quiero dar de baja el seguro de mi coche en la aseguradora que tengo']) assert.equal(esBaja(t), false, t);
});

test('anadirBaja escribe un número que cargarBajas entiende', () => {
    const ruta = path.join(dir, 'bajas.txt');
    fs.writeFileSync(ruta, 'info@pepe.es');   // sin salto de línea final
    anadirBaja(ruta, '34612345678');
    const bajas = cargarBajas(ruta);
    assert.ok(bajas.has('34612345678') && bajas.has('info@pepe.es'));
});

// ── Respuestas ────────────────────────────────────────────────────────────────

const mensaje = (extra) => ({ from: '1234@lid', body: 'hola', fromMe: false, isStatus: false, getContact: async () => ({ number: '612345678' }), ...extra });

test('registra la respuesta de quien recibió un mensaje y usa el número del contacto, no el id @lid', async () => {
    const log = logCon({ enviados: [{ telefono: '612 345 678', fecha: hace(6) }] });
    const bajas = path.join(dir, 'bajas.txt');

    assert.equal(await procesarMensaje(mensaje({ body: 'Me interesa' }), log, bajas), 'respuesta');
    assert.deepEqual([...log.numerosConRespuesta()], ['34612345678']);
    assert.equal(fs.existsSync(bajas), false);
});

test('una baja se registra y se añade a bajas.txt', async () => {
    const log = logCon({ enviados: [{ telefono: '612345678', fecha: hace(6) }] });
    const bajas = path.join(dir, 'bajas.txt');

    assert.equal(await procesarMensaje(mensaje({ body: 'baja' }), log, bajas), 'baja');
    assert.ok(cargarBajas(bajas).has('34612345678'));
    assert.equal(log.datos.respuestas[0].baja, true);
});

test('ignora a quien no hemos escrito, grupos, estados y mensajes propios', async () => {
    const log = logCon({ enviados: [{ telefono: '612345678', fecha: hace(6) }] });
    const bajas = path.join(dir, 'bajas.txt');
    const otro = { getContact: async () => ({ number: '699000000' }) };

    assert.equal(await procesarMensaje(mensaje(otro), log, bajas), null);
    assert.equal(await procesarMensaje(mensaje({ from: '123@g.us' }), log, bajas), null);
    assert.equal(await procesarMensaje(mensaje({ isStatus: true }), log, bajas), null);
    assert.equal(await procesarMensaje(mensaje({ fromMe: true }), log, bajas), null);
    assert.equal(log.datos.respuestas.length, 0);
});

// ── Seguimiento ───────────────────────────────────────────────────────────────

test('seguimiento solo a quien lleva ≥ 5 días, no contestó, no se ha seguido, no está de baja ni en conversación', () => {
    const log = logCon({
        enviados: [
            { telefono: '611111111', fecha: hace(DIAS_ESPERA + 1) },   // sí
            { telefono: '622222222', fecha: hace(2) },                  // muy reciente
            { telefono: '633333333', fecha: hace(10) },                 // contestó
            { telefono: '644444444', fecha: hace(10) },                 // de baja
            { telefono: '655555555', fecha: hace(10) },                 // ya seguido
            { telefono: '655555555', fecha: hace(4), tipo: 'seguimiento' },
            { telefono: '666666666', fecha: hace(10) },                 // ya hay llamada
            { telefono: '677777777', fecha: hace(20) },                 // sí, el más antiguo
        ],
        respuestas: [{ telefono: '633333333' }],
    });
    const filas = ['611111111', '622222222', '633333333', '644444444', '655555555', '666666666', '677777777']
        .map((t, i) => fila(`N${i}`, t, t === '666666666' ? { Llamada: 'Interesado' } : {}));
    const bajas = new Set(['34644444444']);

    const r = candidatosSeguimiento(filas, log, bajas, AHORA);
    assert.deepEqual(r.map(f => f['Teléfono']), ['677777777', '611111111']);
});

test('con la misma puntuación va primero el contactado hace más tiempo; la puntuación manda', () => {
    const log = logCon({ enviados: [
        { telefono: '611111111', fecha: hace(8) }, { telefono: '622222222', fecha: hace(30) }, { telefono: '633333333', fecha: hace(9) },
    ] });
    const filas = [fila('A', '611111111'), fila('B', '622222222'), fila('C', '633333333', { Maqueta: 'c.html' })];
    const r = candidatosSeguimiento(filas, log, new Set(), AHORA, f => (f.Maqueta ? 4 : 0));
    assert.deepEqual(r.map(f => f['Nombre del negocio']), ['C', 'B', 'A']);
});

test('el mensaje de seguimiento nombra al negocio y lleva el pie de baja', () => {
    const m = mensajeSeguimiento('REFORMAS DE LEVANTE - Reformas en Cartagena');
    assert.match(m, /REFORMAS DE LEVANTE/);
    assert.doesNotMatch(m, /Cartagena/);
    assert.ok(m.endsWith(PIE_BAJA));
});

// ── Planificación semanal ─────────────────────────────────────────────────────

test('los seguimientos no cuentan para los 10 nuevos y tienen su propio cupo de 5', () => {
    const enviados = [
        { telefono: '600000001', fecha: hace(1), tipo: 'seguimiento' },
        { telefono: '600000002', fecha: hace(1), tipo: 'seguimiento' },
        { telefono: '600000003', fecha: hace(1) },                // nuevo (log antiguo sin tipo)
        ...Array.from({ length: 6 }, (_, i) => ({ telefono: `61000000${i}`, fecha: hace(9) })),
    ];
    const log = logCon({ enviados });
    const filas = [
        ...Array.from({ length: 6 }, (_, i) => fila(`V${i}`, `61000000${i}`)),
        ...Array.from({ length: 12 }, (_, i) => fila(`Nuevo${i}`, `62000000${String(i).padStart(2, '0')}`)),
    ];

    assert.equal(enviadosEstaSemana(log, AHORA), 1);
    assert.equal(enviadosEstaSemana(log, AHORA, 'seguimiento'), 2);
    const plan = planificarSemana({ filas, log, bajas: new Set(), ahora: AHORA });
    assert.equal(plan.objetivo, 9);
    assert.equal(plan.candidatos.length, 12);
    assert.equal(plan.cupoSeguimientos, 3);
    assert.equal(plan.seguimientos.length, 6);
});

// ── Resumen para el panel ─────────────────────────────────────────────────────

test('resumenSemana: contadores, envíos y respuestas de esta semana e historial de 6 semanas', () => {
    const log = logCon({
        enviados: [
            { nombre: 'Taller Pepe', telefono: '611111111', fecha: hace(1) },                    // martes: nuevo
            { nombre: 'Fisio Sol', telefono: '622222222', fecha: hace(1), tipo: 'seguimiento' },
            { nombre: 'Vieja', telefono: '633333333', fecha: hace(9) },                          // semana anterior
        ],
        respuestas: [{ telefono: '611111111', texto: 'Me interesa', fecha: hace(0.5) }, { telefono: '633333333', texto: 'baja', baja: true, fecha: hace(8) }],
    });
    const r = resumenSemana({ filas: [fila('Nuevo', '655000000')], log, bajas: new Set(), estado: { ok: false }, ahora: AHORA });

    assert.deepEqual(r.semana, { inicio: '2026-12-14', fin: '2026-12-20' });
    assert.deepEqual(r.nuevos, { hechos: 1, objetivo: 10 });
    assert.equal(r.seguimientos.hechos, 1);
    assert.equal(r.candidatos, 1);
    assert.deepEqual(r.envios.map(e => [e.nombre, e.tipo]), [['Taller Pepe', 'inicial'], ['Fisio Sol', 'seguimiento']]);
    assert.deepEqual(r.respuestas.map(x => [x.nombre, x.texto]), [['Taller Pepe', 'Me interesa']]);
    assert.equal(r.historial.length, 6);
    assert.deepEqual(r.historial.at(-1), { inicio: '2026-12-14', nuevos: 1, seguimientos: 1, respuestas: 1 });
    assert.deepEqual(r.historial.at(-2), { inicio: '2026-12-07', nuevos: 1, seguimientos: 0, respuestas: 1 });
    assert.deepEqual(r.ultima, { ok: false });
});

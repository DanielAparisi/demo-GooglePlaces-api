const { test, beforeEach } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const { LogEnvios } = require('../lib/envios');
const { inicioSemana, enviadosEstaSemana, ordenarCandidatos, enviarLote, OBJETIVO_SEMANAL } = require('../lib/semanal');

let dir;
beforeEach(() => { dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wa-sem-')); });

const fila = (nombre, telefono, extra = {}) => ({ 'Nombre del negocio': nombre, 'Teléfono': telefono, ...extra });

test('la semana empieza el lunes a las 00:00', () => {
    // 2026-12-16 es miércoles; 2026-12-20 es domingo → ambos en la semana del lunes 14
    assert.equal(inicioSemana(new Date(2026, 11, 16, 15, 0)).getDate(), 14);
    assert.equal(inicioSemana(new Date(2026, 11, 20, 23, 59)).getDate(), 14);
    assert.equal(inicioSemana(new Date(2026, 11, 21, 0, 1)).getDate(), 21);
});

test('cuenta solo los enviados de esta semana', () => {
    const ruta = path.join(dir, 'log.json');
    fs.writeFileSync(ruta, JSON.stringify({ enviados: [
        { telefono: '1', fecha: new Date(2026, 11, 13, 20).toISOString() },  // domingo anterior
        { telefono: '2', fecha: new Date(2026, 11, 14, 10).toISOString() },  // lunes
        { telefono: '3', fecha: new Date(2026, 11, 15, 10).toISOString() },
    ] }));
    assert.equal(enviadosEstaSemana(new LogEnvios(ruta), new Date(2026, 11, 16, 10)), 2);
});

test('prioriza maqueta, guion y sectores de venta; excluye a los ya llamados', () => {
    const r = ordenarCandidatos([
        fila('Bar', '612000001'),
        fila('Taller Uno', '612000002', { 'Categoría': 'Taller mecánico' }),
        fila('Con maqueta', '612000003', { Maqueta: 'x.html', Guion: 'g' }),
        fila('Ya llamado', '612000004', { Maqueta: 'y.html', Llamada: 'No interesado' }),
    ]);
    assert.deepEqual(r.map(f => f['Nombre del negocio']), ['Con maqueta', 'Taller Uno', 'Bar']);
});

function clienteFalso({ sinWhatsapp = [] } = {}) {
    const enviados = [];
    return {
        enviados,
        getNumberId: async n => (sinWhatsapp.includes(n) ? null : { _serialized: `${n}@c.us` }),
        sendMessage: async (id, texto) => { enviados.push({ id, texto }); },
    };
}

test('completa el objetivo saltando números sin WhatsApp y no pasa de 10', async () => {
    const log = new LogEnvios(path.join(dir, 'log.json'));
    const candidatos = Array.from({ length: 15 }, (_, i) => fila(`N${i}`, `6120000${String(i).padStart(2, '0')}`));
    const client = clienteFalso({ sinWhatsapp: ['34612000001', '34612000003'] });
    let esperas = 0;

    const r = await enviarLote({
        client, log, candidatos, objetivo: OBJETIVO_SEMANAL,
        redactar: async f => `Hola ${f['Nombre del negocio']}`,
        esperar: async () => { esperas++; }, escribir: () => {},
    });

    assert.deepEqual(r, { enviados: 10, fallidos: 2 });
    assert.equal(client.enviados.length, 10);
    assert.equal(new Set(client.enviados.map(e => e.id)).size, 10, 'diez negocios distintos');
    assert.equal(esperas, 9, 'sin pausa tras el último');
    assert.equal(log.datos.enviados.length, 10);
    assert.equal(log.datos.fallidos.length, 2);
});

test('si faltan candidatos envía los que haya', async () => {
    const log = new LogEnvios(path.join(dir, 'log.json'));
    const r = await enviarLote({
        client: clienteFalso(), log, candidatos: [fila('A', '612000010'), fila('B', '612000011')], objetivo: 10,
        redactar: async () => 'hola', esperar: async () => {}, escribir: () => {},
    });
    assert.equal(r.enviados, 2);
});

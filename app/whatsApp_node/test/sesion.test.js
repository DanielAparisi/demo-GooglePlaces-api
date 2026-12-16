const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const { tomar, soltar } = require('../lib/sesion');
const { LogEnvios, cargarBajas } = require('../lib/envios');
const { recuperar } = require('../lib/respuestas');

const temporal = nombre => path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'ws-')), nombre);

test('un envío le quita la sesión a la escucha, pero no a otro envío', async () => {
    const ruta = temporal('s.lock');
    const vivos = new Set([1, 2, 3]);
    const opciones = pid => ({ pid, vivo: p => vivos.has(p), parar: p => vivos.delete(p), pausa: 1 });

    assert.ok(await tomar(ruta, 'escucha', opciones(1)));
    assert.ok(await tomar(ruta, 'envio', opciones(2)));
    assert.ok(!vivos.has(1));
    assert.ok(!await tomar(ruta, 'envio', opciones(3)));
    assert.ok(!await tomar(ruta, 'escucha', opciones(3)));

    soltar(ruta, 3);
    assert.ok(fs.existsSync(ruta), 'solo la suelta quien la tiene');
    vivos.delete(2);
    assert.ok(await tomar(ruta, 'envio', opciones(3)), 'un bloqueo huérfano se reutiliza');
});

test('recupera las bajas que llegaron sin nadie escuchando, una sola vez', async () => {
    const ruta = temporal('log.json');
    const bajas = path.join(path.dirname(ruta), 'bajas.txt');
    fs.writeFileSync(ruta, JSON.stringify({ enviados: [{ telefono: '612345678', fecha: '2026-11-17T10:00:00Z' }] }));
    const segundos = f => Date.parse(f) / 1000;
    const mensaje = (id, body, fecha) => ({
        id: { _serialized: id }, from: '999@lid', body, timestamp: segundos(fecha),
        getContact: async () => ({ number: '34612345678' }),
    });
    const client = {
        getChats: async () => [{
            timestamp: segundos('2026-11-18T10:00:00Z'),
            fetchMessages: async () => [
                mensaje('viejo', 'stop', '2026-10-01T10:00:00Z'),
                mensaje('nuevo', 'baja', '2026-11-18T10:00:00Z'),
            ],
        }],
    };
    const log = new LogEnvios(ruta);
    await recuperar(client, log, bajas);
    await recuperar(client, log, bajas);

    assert.deepStrictEqual(log.datos.respuestas.map(r => [r.id, r.fecha]), [['nuevo', '2026-11-18T10:00:00.000Z']]);
    assert.ok(cargarBajas(bajas).has('34612345678'));
});

test('escribir en el log no pisa lo que otro proceso añadió', () => {
    const ruta = temporal('log.json');
    const a = new LogEnvios(ruta);
    new LogEnvios(ruta).respuesta({ telefono: '612345678' });
    a.enviado({ telefono: '699999999' });

    assert.strictEqual(new LogEnvios(ruta).datos.respuestas.length, 1);
});

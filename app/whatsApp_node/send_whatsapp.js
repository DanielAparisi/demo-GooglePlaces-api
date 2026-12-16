// Envía mensajes de WhatsApp a los leads con móvil.
//
//   node send_whatsapp.js                   → todos los pendientes
//   node send_whatsapp.js --selected-only   → solo los marcados en el panel
//   node send_whatsapp.js --dry-run         → redacta y muestra los mensajes, no conecta ni envía
//   node send_whatsapp.js --semanal         → completa los 10 mensajes de la semana (ver scheduler/)
//   node send_whatsapp.js --escuchar        → solo escucha respuestas y bajas, sin enviar nada
//   node send_whatsapp.js --semana-json     → imprime el estado de la semana en JSON (lo lee el panel)
//
// Nunca escribe dos veces al mismo número (log), ni a quien ha pedido la baja (bajas.txt).
// Si en QR_TIMEOUT_MS nadie vincula la cuenta, o WhatsApp se desconecta, el proceso
// termina: así el panel puede volver a lanzarlo.
const fs = require('fs');

const rutas = require('./lib/rutas');
const { cargarEnv } = require('./lib/ficheros');
const { esMovil, numeroCanonico } = require('./lib/dominio');
const { LogEnvios, cargarBajas, leerCSV, seleccionarPendientes } = require('./lib/envios');
const { redactar } = require('./lib/mensaje');
const semanal = require('./lib/semanal');
const { procesarMensaje, recuperar } = require('./lib/respuestas');
const sesion = require('./lib/sesion');
const { mensajeSeguimiento } = require('./lib/seguimiento');

const DELAY_MS = 8000;
const QR_TIMEOUT_MS = 3 * 60 * 1000;

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

function borrarQR() {
    fs.rmSync(rutas.QR_FILE, { force: true });
}

async function prepararEnvios(args) {
    const filas = leerCSV(rutas.CSV_FILE);
    const log = new LogEnvios(rutas.LOG_FILE);
    const pendientes = seleccionarPendientes(filas, {
        enviados: log.numerosEnviados(),
        bajas: cargarBajas(rutas.BAJAS_FILE),
        soloSeleccionados: args.soloSeleccionados,
    });

    if (args.soloSeleccionados) console.log('Modo: solo leads seleccionados desde la web');
    console.log(`Total en CSV: ${filas.length}`);
    console.log(`Fijos (sin WhatsApp, omitidos): ${filas.filter(f => f['Teléfono'] && !esMovil(f['Teléfono'])).length}`);
    console.log(`Ya enviados:  ${log.datos.enviados.length}`);
    console.log(`Pendientes:   ${pendientes.length}\n`);

    // Los mensajes se redactan antes de conectar WhatsApp
    console.log('Preparando mensajes...');
    const envios = [];
    for (const fila of pendientes) {
        envios.push({ fila, mensaje: await redactar(fila) });
        process.stdout.write('.');
    }
    console.log(' ✓\n');
    return { log, envios };
}

async function enviarTodos(client, log, envios) {
    for (let i = 0; i < envios.length; i++) {
        const { fila, mensaje } = envios[i];
        const nombre = fila['Nombre del negocio'];
        const telefono = String(fila['Teléfono']).trim();
        const numero = numeroCanonico(telefono);

        console.log(`[${i + 1}/${envios.length}] ${nombre} (${telefono})`);
        console.log(`  Mensaje: ${mensaje.slice(0, 80)}...`);
        try {
            // WhatsApp ya no acepta enviar a "<número>@c.us" si nunca habéis hablado
            // ("No LID for user"): hay que resolver antes el id real del número.
            const numberId = await client.getNumberId(numero);
            if (!numberId) throw new Error('El número no tiene WhatsApp');
            await client.sendMessage(numberId._serialized, mensaje);
            log.enviado({ nombre, telefono, chatId: `${numero}@c.us`, mensaje });
            console.log('  Enviado');
        } catch (err) {
            log.fallido({ nombre, telefono, error: err.message });
            console.log(`  Error: ${err.message}`);
        }
        if (i < envios.length - 1) {
            console.log(`  ⏳ Esperando ${DELAY_MS / 1000}s...`);
            await sleep(DELAY_MS);
        }
    }
}

// `ejecutar(client, recibidas)` hace el trabajo una vez conectado; `alFallar(motivo)` avisa si
// no se llega a conectar. En todos los modos se registran las respuestas que vayan llegando.
async function conectar(ejecutar, { alFallar = () => {}, rol = 'envio', log = new LogEnvios(rutas.LOG_FILE) } = {}) {
    while (!await sesion.tomar(rutas.SESION_FILE, rol)) {
        if (rol !== 'escucha') {
            const motivo = '❌ Ya hay otro envío usando WhatsApp: espera a que termine.';
            console.error(motivo);
            alFallar(motivo);
            process.exit(1);
        }
        await sleep(30_000);
    }
    process.on('exit', () => sesion.soltar(rutas.SESION_FILE));

    // Import aquí: arranca Chromium y no hace falta en --dry-run
    const { Client, LocalAuth } = require('whatsapp-web.js');
    const qrcode = require('qrcode-terminal');
    const QRCode = require('qrcode');

    const client = new Client({
        authStrategy: new LocalAuth({ clientId: 'leads-bot' }),
        puppeteer: { handleSIGINT: false, handleSIGTERM: false }, // el cierre lo hacemos aquí
    });

    let cerrando = false;
    const terminar = async (codigo, motivo) => {
        if (cerrando) return;
        cerrando = true;
        clearTimeout(limiteQR);
        borrarQR();
        if (motivo) console.error(motivo);
        if (codigo !== 0) alFallar(motivo);
        try { await client.destroy(); } catch { /* ya cerrado */ }
        process.exit(codigo);
    };
    process.once('SIGTERM', () => terminar(0));
    process.once('SIGINT', () => terminar(0));

    const limiteQR = setTimeout(
        () => terminar(1, `⏱ Nadie ha vinculado WhatsApp en ${QR_TIMEOUT_MS / 60000} min. Vuelve a lanzarlo desde el panel.`),
        QR_TIMEOUT_MS,
    );

    const recibidas = { respuestas: 0, bajas: 0 };
    const anotar = (tipo, msg) => {
        recibidas.respuestas++;
        if (tipo === 'baja') recibidas.bajas++;
        console.log(`💬 ${tipo === 'baja' ? 'Baja' : 'Respuesta'} de ${msg.from}`);
        if (rol === 'escucha') semanal.avisar(tipo === 'baja' ? 'Han pedido la baja' : 'Te han respondido', 'Míralo en el panel y en WhatsApp.');
    };
    // De uno en uno: así el mismo mensaje no se registra dos veces.
    let cola = Promise.resolve();
    const encolar = tarea => (cola = cola.then(tarea).catch(err => console.warn(`No se pudo procesar un mensaje entrante: ${err.message}`)));
    client.on('message', msg => encolar(async () => {
        const tipo = await procesarMensaje(msg, log, rutas.BAJAS_FILE);
        if (tipo) anotar(tipo, msg);
    }));

    client.on('qr', async (qr) => {
        // La escucha corre sola: sin nadie delante no tiene sentido enseñar un QR.
        if (rol === 'escucha') return terminar(3, 'WhatsApp no está vinculado: lanza un envío desde el panel y escanea el QR.');
        qrcode.generate(qr, { small: true });
        await QRCode.toFile(rutas.QR_FILE, qr, { width: 400 });
        fs.chmodSync(rutas.QR_FILE, 0o600);
        console.log(`\nQR guardado en ${rutas.QR_FILE}: escanéalo desde el panel.\n`);
    });

    client.on('ready', async () => {
        clearTimeout(limiteQR);
        borrarQR(); // ya no sirve: que el panel no siga mostrándolo
        console.log('✅ WhatsApp conectado.\n');
        try {
            await encolar(() => recuperar(client, log, rutas.BAJAS_FILE, anotar));
            await ejecutar(client, recibidas);
        } catch (err) {
            return terminar(1, `❌ ${err.message}`);
        }
        await terminar(0);
    });

    client.on('auth_failure', () =>
        terminar(rol === 'escucha' ? 3 : 1, '❌ Fallo de autenticación. Borra la carpeta .wwebjs_auth y vuelve a intentarlo.'));

    client.on('disconnected', (motivo) =>
        terminar(1, `❌ WhatsApp se ha desconectado (${motivo}). Lo ya enviado está en el log; vuelve a lanzarlo para seguir.`));

    client.initialize().catch(err => terminar(1, `❌ No se pudo abrir WhatsApp: ${err.message}`));
}

function conectarYEnviar(log, envios) {
    return conectar(async (client) => {
        await enviarTodos(client, log, envios);
        console.log(`\nCompletado. ${log.resumen()}`);
    }, { log });
}

// Se queda conectado hasta que un envío le pida la sesión (SIGTERM) o se corte.
function escuchar() {
    return conectar(() => new Promise(() => {
        console.log('Escuchando respuestas y bajas...');
    }), { rol: 'escucha' });
}

// ── Lote semanal ──────────────────────────────────────────────────────────────
// Tras conectar se espera un poco para recibir las respuestas pendientes (así no se hace
// seguimiento a quien ya ha contestado) y al terminar se sigue escuchando unos minutos.
const SYNC_MS = 30_000;
const ESCUCHA_MS = 2 * 60 * 1000;

function planActual(log) {
    return semanal.planificarSemana({
        filas: leerCSV(rutas.CSV_FILE), log, bajas: cargarBajas(rutas.BAJAS_FILE),
    });
}

function mostrarPlan(plan) {
    console.log(`Esta semana: ${plan.hechos}/${semanal.OBJETIVO_SEMANAL} mensajes nuevos.`);
    console.log(`Candidatos nuevos con móvil: ${plan.candidatos.length} · seguimientos posibles: ${plan.seguimientos.length} (cupo ${plan.cupoSeguimientos})`);
}

async function mainSemanal(dryRun) {
    const log = new LogEnvios(rutas.LOG_FILE);

    if (dryRun) {
        const plan = planActual(log);
        mostrarPlan(plan);
        for (const fila of plan.candidatos.slice(0, plan.objetivo)) {
            console.log(`── NUEVO: ${fila['Nombre del negocio']} (${fila['Teléfono']})\n${await redactar(fila)}\n`);
        }
        for (const fila of plan.seguimientos.slice(0, plan.cupoSeguimientos)) {
            console.log(`── SEGUIMIENTO: ${fila['Nombre del negocio']} (${fila['Teléfono']})\n${mensajeSeguimiento(fila['Nombre del negocio'])}\n`);
        }
        console.log('Modo --dry-run: no se ha enviado nada.');
        return 0;
    }

    const falloAviso = (motivo) => {
        semanal.guardarEstado(rutas.ESTADO_FILE, { ok: false, motivo });
        semanal.avisar('WhatsApp semanal NO enviado', `${motivo} Abre el panel o lanza el envío a mano; mañana se reintenta.`);
    };
    // Se conecta siempre, aunque no toque enviar nada: así se registran las respuestas y las bajas.
    await conectar(async (client, recibidas) => {
        await sleep(SYNC_MS);

        const plan = planActual(log);
        mostrarPlan(plan);
        if (plan.objetivo > plan.candidatos.length) {
            semanal.avisar('Quedan pocos leads', `Solo ${plan.candidatos.length} candidatos para los ${plan.objetivo} mensajes que faltan esta semana. Busca más leads.`);
        }
        const nuevos = await semanal.enviarLote({ client, log, candidatos: plan.candidatos, objetivo: plan.objetivo, redactar });
        if (nuevos.enviados > 0 && plan.seguimientos.length > 0) await semanal.pausa();
        const seg = await semanal.enviarLote({
            client, log, candidatos: plan.seguimientos, objetivo: plan.cupoSeguimientos, tipo: 'seguimiento',
            redactar: async fila => mensajeSeguimiento(fila['Nombre del negocio']),
        });

        const total = semanal.enviadosEstaSemana(log);
        console.log(`\nSemana: ${total}/${semanal.OBJETIVO_SEMANAL} nuevos (${nuevos.fallidos} fallidos), ${seg.enviados} seguimientos. Escuchando respuestas...`);
        const completo = total >= semanal.OBJETIVO_SEMANAL;
        semanal.guardarEstado(rutas.ESTADO_FILE, { ok: completo, nuevos: nuevos.enviados, fallidos: nuevos.fallidos, seguimientos: seg.enviados, semana: total });
        if (!completo) semanal.avisar('WhatsApp semanal incompleto', `Van ${total}/${semanal.OBJETIVO_SEMANAL}: faltan leads con WhatsApp. Busca más.`);

        await sleep(ESCUCHA_MS);
        const { respuestas, bajas } = recibidas;
        if (respuestas) semanal.avisar('Han respondido a tus mensajes', `${respuestas} respuesta(s)${bajas ? `, ${bajas} baja(s)` : ''}. Míralo en WhatsApp.`);
    }, { alFallar: falloAviso, log });
    return null;
}

// Para el panel: no conecta, no escribe nada y solo imprime JSON.
function semanaJson() {
    let estado = null;
    try { estado = JSON.parse(fs.readFileSync(rutas.ESTADO_FILE, 'utf8')); } catch { /* aún no hay ejecución */ }
    const resumen = semanal.resumenSemana({
        filas: fs.existsSync(rutas.CSV_FILE) ? leerCSV(rutas.CSV_FILE) : [],
        log: new LogEnvios(rutas.LOG_FILE), bajas: cargarBajas(rutas.BAJAS_FILE), estado,
    });
    process.stdout.write(JSON.stringify(resumen));
    return 0;
}

async function main(argv = process.argv.slice(2)) {
    cargarEnv(rutas.ENV_FILE);
    const args = { soloSeleccionados: argv.includes('--selected-only'), dryRun: argv.includes('--dry-run') };
    if (argv.includes('--semana-json')) return semanaJson();
    if (argv.includes('--semanal')) return mainSemanal(args.dryRun);
    if (argv.includes('--escuchar')) {
        await escuchar();
        return null;
    }

    const { log, envios } = await prepararEnvios(args);
    if (envios.length === 0) {
        console.log('No hay mensajes pendientes.');
        return 0;
    }
    if (args.dryRun) {
        for (const { fila, mensaje } of envios) {
            console.log(`── ${fila['Nombre del negocio']} (${fila['Teléfono']})\n${mensaje}\n`);
        }
        console.log('Modo --dry-run: no se ha enviado nada.');
        return 0;
    }
    await conectarYEnviar(log, envios);
    return null; // el proceso termina desde los eventos del cliente
}

if (require.main === module) {
    main()
        .then(codigo => { if (codigo !== null) process.exit(codigo); })
        .catch(err => { console.error(err); process.exit(1); });
}

module.exports = { main };


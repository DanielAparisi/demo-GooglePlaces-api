// Respuestas entrantes: registra quién contesta y da de baja a quien lo pide.
const fs = require('fs');

const { numeroCanonico } = require('./dominio');

// El pie de cada mensaje dice 'responde "baja"'. También se acepta "stop" y que lo escriban
// dentro de una frase corta ("baja por favor"), pero no en un mensaje largo donde la palabra
// sale por otra razón ("dar de baja el seguro").
function esBaja(texto) {
    const t = String(texto ?? '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').trim();
    return t.length <= 40 && /\b(baja|stop|no mas mensajes|no me escribas|no molestes)\b/.test(t);
}

function anadirBaja(ruta, numero, motivo = 'baja por WhatsApp') {
    const linea = `${numero}  # ${motivo} ${new Date().toISOString().slice(0, 10)}\n`;
    const previo = fs.existsSync(ruta) ? fs.readFileSync(ruta, 'utf8') : '';
    fs.writeFileSync(ruta, previo && !previo.endsWith('\n') ? `${previo}\n${linea}` : previo + linea, { mode: 0o600 });
}

// Procesa un mensaje entrante de whatsapp-web.js. Ignora grupos, estados, mensajes propios, a
// cualquiera a quien no hayamos escrito, lo anterior a nuestro primer mensaje y lo ya
// registrado. Devuelve 'baja', 'respuesta' o null.
async function procesarMensaje(msg, log, ficheroBajas) {
    if (msg.fromMe || msg.isStatus || String(msg.from).endsWith('@g.us') || msg.from === 'status@broadcast') return null;
    // WhatsApp usa ids "@lid" que no son el teléfono: el número real está en el contacto.
    const contacto = await msg.getContact();
    const numero = numeroCanonico(contacto?.number || String(msg.from).split('@')[0]);
    if (!numero) return null;
    log.recargar();
    const primero = Math.min(...log.datos.enviados
        .filter(e => numeroCanonico(e.telefono) === numero).map(e => new Date(e.fecha).getTime()));
    if (!Number.isFinite(primero)) return null; // nunca le hemos escrito

    const id = msg.id?._serialized;
    if (id && log.datos.respuestas.some(r => r.id === id)) return null;
    const cuando = msg.timestamp ? msg.timestamp * 1000 : Date.now();
    if (cuando < primero - 60_000) return null; // conversación anterior a la campaña

    const baja = esBaja(msg.body);
    log.respuesta({ id, telefono: numero, texto: String(msg.body ?? '').slice(0, 300), baja, fecha: new Date(cuando).toISOString() });
    if (baja) anadirBaja(ficheroBajas, numero);
    return baja ? 'baja' : 'respuesta';
}

// Repasa los chats recientes para recoger lo que llegó con el PC apagado o sin nadie
// escuchando. `alRecibir` se llama por cada respuesta o baja nueva.
async function recuperar(client, log, ficheroBajas, alRecibir = () => {}) {
    const desde = Math.min(...log.datos.enviados.map(e => new Date(e.fecha).getTime()));
    if (!Number.isFinite(desde)) return;
    for (const chat of await client.getChats()) {
        if (chat.isGroup || (chat.timestamp ?? 0) * 1000 < desde) continue;
        try {
            for (const msg of await chat.fetchMessages({ limit: 20 })) {
                const tipo = await procesarMensaje(msg, log, ficheroBajas);
                if (tipo) alRecibir(tipo, msg);
            }
        } catch (err) {
            console.warn(`No se pudo revisar un chat: ${err.message}`);
        }
    }
}

module.exports = { esBaja, anadirBaja, procesarMensaje, recuperar };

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

// Procesa un mensaje entrante de whatsapp-web.js. Ignora grupos, estados, mensajes propios y
// a cualquiera a quien no hayamos escrito nosotros. Devuelve 'baja', 'respuesta' o null.
async function procesarMensaje(msg, log, ficheroBajas) {
    if (msg.fromMe || msg.isStatus || String(msg.from).endsWith('@g.us') || msg.from === 'status@broadcast') return null;
    // WhatsApp usa ids "@lid" que no son el teléfono: el número real está en el contacto.
    const contacto = await msg.getContact();
    const numero = numeroCanonico(contacto?.number || String(msg.from).split('@')[0]);
    if (!numero || !log.numerosEnviados().has(numero)) return null;

    const baja = esBaja(msg.body);
    log.respuesta({ telefono: numero, texto: String(msg.body ?? '').slice(0, 300), baja });
    if (baja) anadirBaja(ficheroBajas, numero);
    return baja ? 'baja' : 'respuesta';
}

module.exports = { esBaja, anadirBaja, procesarMensaje };

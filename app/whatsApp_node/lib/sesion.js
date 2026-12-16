// La sesión de WhatsApp (.wwebjs_auth) solo puede abrirla un proceso a la vez. Este fichero
// de bloqueo lo reparte: los envíos tienen prioridad y la escucha les cede el sitio.
const fs = require('fs');
const path = require('path');

const ESPERA_CIERRE_MS = 30_000;
const dormir = ms => new Promise(resolve => setTimeout(resolve, ms));

// ¿Sigue vivo ese proceso y es de verdad el nuestro? (un PID antiguo puede estar reutilizado)
function sigueVivo(pid) {
    try { process.kill(pid, 0); } catch { return false; }
    try { return fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').includes('send_whatsapp'); }
    catch { return true; } // sin /proc (macOS): nos fiamos del PID
}

function leer(ruta) {
    try { return JSON.parse(fs.readFileSync(ruta, 'utf8')); } catch { return null; }
}

// Devuelve true si la sesión es nuestra. `rol`: 'envio' o 'escucha'.
async function tomar(ruta, rol, { vivo = sigueVivo, parar = pid => process.kill(pid, 'SIGTERM'), pausa = 500, pid = process.pid } = {}) {
    fs.mkdirSync(path.dirname(ruta), { recursive: true });
    for (let intento = 0; intento < 2; intento++) {
        try {
            fs.writeFileSync(ruta, JSON.stringify({ pid, rol }), { flag: 'wx', mode: 0o600 });
            return true;
        } catch (err) {
            if (err.code !== 'EEXIST') throw err;
        }
        const otro = leer(ruta);
        if (otro && otro.pid !== pid && vivo(otro.pid)) {
            if (!(rol === 'envio' && otro.rol === 'escucha')) return false;
            parar(otro.pid);
            for (let t = 0; t < ESPERA_CIERRE_MS && vivo(otro.pid); t += pausa) await dormir(pausa);
            if (vivo(otro.pid)) return false;
        }
        fs.rmSync(ruta, { force: true }); // bloqueo huérfano o ya liberado
    }
    return false;
}

function soltar(ruta, pid = process.pid) {
    if (leer(ruta)?.pid === pid) fs.rmSync(ruta, { force: true });
}

module.exports = { tomar, soltar };

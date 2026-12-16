import { useMemo, useState } from 'react';
import { useApiStatus } from '../../hooks/useApiStatus';
import { useSemana } from '../../hooks/useSemana';
import { api } from '../../lib/api';
import { btn, formatoNumero } from '../../lib/ui';
import type { LlamadaEstado } from '../../types/lead';
import type { ResumenSemana } from '../../types/semana';
import { AppHeader } from '../layout/AppHeader';
import { RefreshIcon } from '../ui/icons';

type Tono = 'danger' | 'warning' | 'info' | 'success';
interface Aviso {
  tono: Tono;
  titulo: string;
  texto: string;
}

const TONOS: Record<Tono, string> = {
  danger: 'border-red-500/25 bg-red-500/10 text-red-200',
  warning: 'border-amber-500/25 bg-amber-500/10 text-amber-200',
  info: 'border-brand-500/25 bg-brand-500/10 text-brand-200',
  success: 'border-emerald-500/25 bg-emerald-500/10 text-emerald-200',
};

const fechaCorta = (iso: string) =>
  new Intl.DateTimeFormat('es-ES', { day: 'numeric', month: 'short' }).format(new Date(`${iso}T00:00:00`));
const diaHora = (iso: string) =>
  new Intl.DateTimeFormat('es-ES', { weekday: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date(iso));
const plural = (n: number, uno: string, varios: string) => `${formatoNumero(n)} ${n === 1 ? uno : varios}`;

/** Lo que el sistema quiere decirte: solo avisos accionables, el más urgente primero. */
export function avisos(d: ResumenSemana): Aviso[] {
  const lista: Aviso[] = [];
  const faltan = Math.max(0, d.nuevos.objetivo - d.nuevos.hechos);
  if (d.ultima && !d.ultima.ok && d.ultima.motivo) {
    lista.push({ tono: 'danger', titulo: 'El último envío falló', texto: `${d.ultima.motivo} Se reintenta el siguiente día laborable; si es WhatsApp sin vincular, escanea el QR desde Leads.` });
  }
  if (faltan > 0 && d.candidatos < faltan) {
    lista.push({
      tono: 'warning',
      titulo: 'Faltan leads para cumplir la semana',
      texto: `Quedan ${plural(d.candidatos, 'candidato', 'candidatos')} con móvil para ${plural(faltan, 'mensaje', 'mensajes')} pendientes. Añade leads desde Leads → «Añadir lead» o lanza más búsquedas.`,
    });
  }
  if (d.respuestas.some((r) => !r.baja)) {
    lista.push({ tono: 'success', titulo: 'Te han respondido', texto: 'Contesta desde tu WhatsApp y marca aquí abajo cómo ha ido. Ya no recibirán seguimiento.' });
  }
  if (d.seguimientos.pendientes > 0 && d.seguimientos.hechos < d.seguimientos.cupo) {
    lista.push({ tono: 'info', titulo: 'Seguimientos disponibles', texto: `${plural(d.seguimientos.pendientes, 'lead lleva', 'leads llevan')} 5 días o más sin contestar; se enviarán hasta ${d.seguimientos.cupo - d.seguimientos.hechos} más esta semana.` });
  }
  if (faltan === 0) lista.push({ tono: 'success', titulo: 'Cupo semanal completo', texto: `Los ${d.nuevos.objetivo} mensajes nuevos de la semana ya están enviados.` });
  return lista;
}

function Progreso({ etiqueta, hechos, total, pie }: { etiqueta: string; hechos: number; total: number; pie: string }) {
  const pct = Math.min(100, Math.round((hechos / total) * 100));
  const completo = hechos >= total;
  return (
    <div className="bg-slate-900 px-4 py-3 sm:px-5 sm:py-4">
      <dt className="text-xs font-medium text-slate-400">{etiqueta}</dt>
      <dd className="mt-1 flex items-baseline gap-1 text-2xl font-semibold tracking-tight tabular-nums text-slate-100">
        {hechos}
        <span className="text-sm font-normal text-slate-500">/ {total}</span>
      </dd>
      <div
        role="progressbar"
        aria-label={etiqueta}
        aria-valuemin={0}
        aria-valuemax={total}
        aria-valuenow={hechos}
        className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-800"
      >
        <div className={`h-full rounded-full transition-all ${completo ? 'bg-emerald-500' : 'bg-brand-500'}`} style={{ width: `${pct}%` }} />
      </div>
      <dd className="mt-1.5 text-xs text-slate-500">{pie}</dd>
    </div>
  );
}

function Dato({ etiqueta, valor, pie, acento }: { etiqueta: string; valor: number; pie: string; acento?: boolean }) {
  return (
    <div className="bg-slate-900 px-4 py-3 sm:px-5 sm:py-4">
      <dt className="text-xs font-medium text-slate-400">{etiqueta}</dt>
      <dd className={`mt-1 text-2xl font-semibold tracking-tight tabular-nums ${acento ? 'text-emerald-300' : 'text-slate-100'}`}>{formatoNumero(valor)}</dd>
      <dd className="mt-3.5 text-xs text-slate-500">{pie}</dd>
    </div>
  );
}

function Historial({ datos }: { datos: ResumenSemana['historial'] }) {
  const max = Math.max(1, ...datos.map((h) => h.nuevos + h.seguimientos));
  return (
    <section className="rounded-card border border-slate-800 bg-slate-900/40">
      <header className="border-b border-slate-800 px-4 py-3 sm:px-5">
        <h2 className="text-sm font-medium text-slate-200">Últimas 6 semanas</h2>
        <p className="text-xs text-slate-500">Mensajes enviados cada semana (nuevos y seguimientos) y respuestas recibidas.</p>
      </header>
      <ul className="space-y-2.5 p-4 sm:p-5">
        {datos.map((h, i) => (
          <li key={h.inicio} className="grid grid-cols-[4.5rem_1fr_auto] items-center gap-3 text-xs">
            <span className={`tabular-nums ${i === datos.length - 1 ? 'font-medium text-slate-200' : 'text-slate-500'}`}>{fechaCorta(h.inicio)}</span>
            <div className="flex h-3 overflow-hidden rounded bg-slate-800/60" aria-hidden="true">
              <div className="bg-brand-500" style={{ width: `${(h.nuevos / max) * 100}%` }} />
              <div className="bg-slate-500" style={{ width: `${(h.seguimientos / max) * 100}%` }} />
            </div>
            <span className="tabular-nums text-slate-400">
              {h.nuevos} + {h.seguimientos}
              {h.respuestas > 0 && <span className="ml-2 text-emerald-300">{plural(h.respuestas, 'respuesta', 'respuestas')}</span>}
            </span>
          </li>
        ))}
      </ul>
      <p className="flex gap-4 border-t border-slate-800 px-4 py-2.5 text-xs text-slate-500 sm:px-5">
        <span><span className="mr-1.5 inline-block h-2 w-2 rounded-sm bg-brand-500" />Nuevos</span>
        <span><span className="mr-1.5 inline-block h-2 w-2 rounded-sm bg-slate-500" />Seguimientos</span>
      </p>
    </section>
  );
}

/** Marca el resultado sin salir de la semana: es lo que hace aprender al modelo. */
function ResultadoRapido({ id, llamada, onGuardado }: { id: number; llamada: string; onGuardado: () => void }) {
  const [error, setError] = useState(false);
  if (llamada === 'Interesado' || llamada === 'No interesado') {
    return <p className="mt-1.5 text-xs text-slate-500">Marcado: {llamada === 'Interesado' ? 'Interesado' : 'Descartado'}</p>;
  }
  const marcar = async (estado: LlamadaEstado) => {
    setError(false);
    try {
      await api.setLlamada(id, estado);
      onGuardado();
    } catch {
      setError(true);
    }
  };
  return (
    <div className="mt-2 flex flex-wrap items-center gap-2">
      <button type="button" onClick={() => void marcar('Interesado')} className={btn('success', 'sm')}>Interesado</button>
      <button type="button" onClick={() => void marcar('No interesado')} className={btn('ghost', 'sm')}>Descartado</button>
      {error && <span role="alert" className="text-xs text-red-300">No se ha guardado, prueba otra vez.</span>}
    </div>
  );
}

function Cargando() {
  return (
    <div className="space-y-6" aria-busy="true" aria-label="Cargando la semana">
      <div className="h-28 animate-pulse rounded-card bg-slate-800/50" />
      <div className="h-40 animate-pulse rounded-card bg-slate-800/40" />
      <div className="h-56 animate-pulse rounded-card bg-slate-800/30" />
    </div>
  );
}

/** Panel de la semana: ¿se está cumpliendo el envío semanal? ¿qué falta? ¿quién ha respondido? */
export default function SemanaApp() {
  const { connected } = useApiStatus();
  const { datos, error, cargando, recargar } = useSemana();
  const lista = useMemo(() => (datos ? avisos(datos) : []), [datos]);

  return (
    <>
      <AppHeader seccion="semana" apiConnected={connected} />

      <main className="mx-auto max-w-7xl space-y-6 px-4 pb-16 pt-6 sm:px-6">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h1 className="text-xl font-semibold tracking-tight text-slate-100">Semana</h1>
            <p className="mt-1 text-sm text-slate-400">
              {datos ? `Del ${fechaCorta(datos.semana.inicio)} al ${fechaCorta(datos.semana.fin)}. ` : ''}
              10 mensajes nuevos y hasta 5 seguimientos por semana, enviados solos.
            </p>
          </div>
          <button type="button" onClick={() => void recargar()} className={btn('ghost', 'icon')} aria-label="Actualizar" title="Actualizar" disabled={cargando}>
            <RefreshIcon className={`h-3.5 w-3.5 ${cargando && datos ? 'animate-spin' : ''}`} />
          </button>
        </div>

        {error && !datos ? (
          <div className="rounded-card border border-red-500/20 bg-red-500/10 px-4 py-6 text-center text-sm">
            <p className="font-medium text-red-300">No se ha podido cargar la semana</p>
            <p className="mt-1 text-red-200/70">{error}. Comprueba que el backend está arrancado en el puerto 8000 y que Node está instalado.</p>
            <button type="button" onClick={() => void recargar()} className={`${btn('secondary', 'sm')} mt-3`}>
              <RefreshIcon /> Reintentar
            </button>
          </div>
        ) : !datos ? (
          <Cargando />
        ) : (
          <>
            {lista.length > 0 && (
              <ul className="space-y-2">
                {lista.map((a) => (
                  <li key={a.titulo} role={a.tono === 'danger' ? 'alert' : undefined} className={`rounded-lg border px-4 py-3 text-sm ${TONOS[a.tono]}`}>
                    <span className="font-medium">{a.titulo}.</span> <span className="opacity-80">{a.texto}</span>
                  </li>
                ))}
              </ul>
            )}

            <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-card border border-slate-800 bg-slate-800 lg:grid-cols-4">
              <Progreso etiqueta="Mensajes nuevos" hechos={datos.nuevos.hechos} total={datos.nuevos.objetivo} pie="a negocios distintos" />
              <Progreso etiqueta="Seguimientos" hechos={datos.seguimientos.hechos} total={datos.seguimientos.cupo} pie={`${datos.seguimientos.pendientes} listos para seguir`} />
              <Dato etiqueta="Candidatos nuevos" valor={datos.candidatos} pie="con móvil, sin contactar" />
              <Dato etiqueta="Respuestas" valor={datos.respuestas.length} pie="esta semana" acento={datos.respuestas.length > 0} />
            </dl>

            {datos.ultima && (
              <p className="text-xs text-slate-500">
                Última ejecución: {diaHora(datos.ultima.fecha)} · {datos.ultima.ok ? 'completada' : 'con incidencias'}
              </p>
            )}

            <div className="grid items-start gap-6 lg:grid-cols-2">
              <section className="rounded-card border border-slate-800 bg-slate-900/40">
                <header className="border-b border-slate-800 px-4 py-3 sm:px-5">
                  <h2 className="text-sm font-medium text-slate-200">Enviados esta semana</h2>
                </header>
                {datos.envios.length === 0 ? (
                  <p className="px-4 py-10 text-center text-sm text-slate-500">Aún no se ha enviado nada esta semana. El envío automático sale de lunes a viernes a las 10:00.</p>
                ) : (
                  <ul className="divide-y divide-slate-800/70">
                    {datos.envios.map((e, i) => (
                      <li key={`${e.nombre}-${i}`} className="flex items-center justify-between gap-3 px-4 py-2.5 text-sm sm:px-5">
                        <span className="truncate text-slate-200" title={e.nombre}>{e.nombre}</span>
                        <span className="flex shrink-0 items-center gap-2 text-xs text-slate-500">
                          {e.tipo === 'seguimiento' && <span className="rounded-md bg-slate-500/10 px-1.5 py-0.5 text-slate-300 ring-1 ring-inset ring-slate-500/20">seguimiento</span>}
                          {diaHora(e.fecha)}
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </section>

              <section className="rounded-card border border-slate-800 bg-slate-900/40">
                <header className="border-b border-slate-800 px-4 py-3 sm:px-5">
                  <h2 className="text-sm font-medium text-slate-200">Respuestas</h2>
                </header>
                {datos.respuestas.length === 0 ? (
                  <p className="px-4 py-10 text-center text-sm text-slate-500">Nadie ha respondido todavía esta semana. Las que llegan con el PC apagado se recogen al volver a conectar.</p>
                ) : (
                  <ul className="divide-y divide-slate-800/70">
                    {datos.respuestas.map((r, i) => (
                      <li key={`${r.nombre}-${i}`} className="px-4 py-2.5 text-sm sm:px-5">
                        <div className="flex items-center justify-between gap-3">
                          <span className="truncate font-medium text-slate-200" title={r.nombre}>{r.nombre}</span>
                          <span className="flex shrink-0 items-center gap-2 text-xs text-slate-500">
                            {r.baja && <span className="rounded-md bg-red-500/10 px-1.5 py-0.5 text-red-300 ring-1 ring-inset ring-red-500/20">baja</span>}
                            {diaHora(r.fecha)}
                          </span>
                        </div>
                        {r.texto && <p className="mt-0.5 line-clamp-2 text-xs text-slate-400">«{r.texto}»</p>}
                        {!r.baja && r.id !== null && <ResultadoRapido id={r.id} llamada={r.llamada} onGuardado={() => void recargar()} />}
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            </div>

            <Historial datos={datos.historial} />
          </>
        )}
      </main>
    </>
  );
}

import { useEffect, useRef, useState } from 'react';
import type { NuevoLead } from '../../types/lead';
import { btn } from '../../lib/ui';
import { Modal } from '../ui/Modal';
import { SpinnerIcon } from '../ui/icons';

interface AddLeadModalProps {
  open: boolean;
  onClose: () => void;
  /** Crea el lead; lanza un Error con un mensaje legible si el backend lo rechaza. */
  onCreate: (lead: NuevoLead) => Promise<void>;
}

const SECTORES = [
  'Reformas', 'Taller mecánico', 'Fisioterapia', 'Electricista', 'Fontanería', 'Cerrajería', 'Carpintería',
  'Pintor', 'Peluquería', 'Estética', 'Autoescuela', 'Academia', 'Negocio',
];
const FUENTES = [
  { valor: 'milanuncios', texto: 'Milanuncios' },
  { valor: 'calle', texto: 'Lo vi por la calle' },
  { valor: 'paginas_amarillas', texto: 'Páginas Amarillas' },
  { valor: 'recomendacion', texto: 'Recomendación' },
  { valor: 'manual', texto: 'Otra' },
];

const VACIO: NuevoLead = { nombre: '', telefono: '', ciudad: '', sector: 'Negocio', fuente: 'milanuncios', email: '', nota: '' };
type Campo = 'nombre' | 'telefono' | 'ciudad' | 'email';
type Errores = Partial<Record<Campo, string>>;

const INPUT =
  'h-9 w-full rounded-lg border bg-slate-900 px-3 text-sm text-slate-100 placeholder:text-slate-500 outline-none transition ' +
  'focus:border-brand-500 focus:ring-3 focus:ring-brand-500/20';
const LABEL = 'text-xs font-medium text-slate-300';

/** Mismas reglas que el backend (LeadsService.crear), para avisar antes de enviar. */
function validar(campo: Campo, v: NuevoLead): string | undefined {
  switch (campo) {
    case 'nombre':
      return v.nombre.trim() ? undefined : 'Escribe el nombre del negocio.';
    case 'ciudad':
      return v.ciudad.trim() ? undefined : 'Escribe la ciudad o el pueblo, p. ej. Molina de Segura.';
    case 'telefono': {
      const d = v.telefono.replace(/[^\d+]/g, '').replace(/^\+?34/, '');
      return /^\d{9}$/.test(d) ? undefined : 'Introduce un teléfono español de 9 dígitos, p. ej. 612 34 56 78.';
    }
    case 'email':
      return !v.email.trim() || /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v.email.trim())
        ? undefined
        : 'Introduce un email válido, p. ej. nombre@empresa.com.';
  }
}

export function AddLeadModal({ open, onClose, onCreate }: AddLeadModalProps) {
  const [form, setForm] = useState<NuevoLead>(VACIO);
  const [errores, setErrores] = useState<Errores>({});
  const [busy, setBusy] = useState(false);
  const formRef = useRef<HTMLFormElement>(null);

  useEffect(() => {
    if (open) {
      setForm(VACIO);
      setErrores({});
      setBusy(false);
    }
  }, [open]);

  const set = <K extends keyof NuevoLead>(k: K, v: NuevoLead[K]) => setForm((f) => ({ ...f, [k]: v }));
  const alSalir = (campo: Campo) => setErrores((e) => ({ ...e, [campo]: validar(campo, form) }));

  const enfocar = (campo: Campo) => formRef.current?.querySelector<HTMLInputElement>(`[name="${campo}"]`)?.focus();

  const submit = async (e: { preventDefault: () => void }) => {
    e.preventDefault();
    if (busy) return;
    const campos: Campo[] = ['nombre', 'telefono', 'ciudad', 'email'];
    const nuevos: Errores = {};
    for (const c of campos) nuevos[c] = validar(c, form);
    setErrores(nuevos);
    const primero = campos.find((c) => nuevos[c]);
    if (primero) return enfocar(primero);

    setBusy(true);
    try {
      await onCreate(form);
      onClose();
    } catch (err) {
      // Lo más habitual: "Ya existe: X tiene ese teléfono". Se muestra junto al teléfono.
      setErrores({ telefono: err instanceof Error ? err.message : 'No se pudo añadir el lead.' });
      setBusy(false);
      enfocar('telefono');
    }
  };

  const campo = (c: Campo, etiqueta: string, props: React.InputHTMLAttributes<HTMLInputElement>, ayuda?: string) => (
    <div className="space-y-1">
      <label htmlFor={`nuevo-${c}`} className={LABEL}>{etiqueta}</label>
      <input
        id={`nuevo-${c}`}
        name={c}
        value={form[c]}
        onChange={(e) => set(c, e.target.value)}
        onBlur={() => alSalir(c)}
        aria-invalid={errores[c] ? true : undefined}
        aria-describedby={errores[c] ? `nuevo-${c}-error` : ayuda ? `nuevo-${c}-ayuda` : undefined}
        className={`${INPUT} ${errores[c] ? 'border-red-500/70' : 'border-slate-700'}`}
        {...props}
      />
      {errores[c] ? (
        <p id={`nuevo-${c}-error`} role="alert" className="text-xs text-red-300">{errores[c]}</p>
      ) : (
        ayuda && <p id={`nuevo-${c}-ayuda`} className="text-xs text-slate-500">{ayuda}</p>
      )}
    </div>
  );

  return (
    <Modal open={open} onClose={onClose} label="Añadir lead" className="w-full max-w-lg">
      <form ref={formRef} onSubmit={(e) => void submit(e)} noValidate className="space-y-4">
        <div>
          <h2 className="text-base font-semibold text-slate-100">Añadir lead a mano</h2>
          <p className="mt-1 text-sm text-slate-400">Para negocios de Milanuncios o que ves por la calle. Entra en el mismo flujo de guion, maqueta y WhatsApp.</p>
        </div>

        {campo('nombre', 'Nombre del negocio', { autoFocus: true, autoComplete: 'off', placeholder: 'Fontanería Ruiz' })}

        <div className="grid gap-4 sm:grid-cols-2">
          {campo('telefono', 'Teléfono', { type: 'tel', inputMode: 'tel', autoComplete: 'off', placeholder: '612 34 56 78' }, 'Si es móvil, entra en el envío semanal de WhatsApp.')}
          {campo('ciudad', 'Ciudad o pueblo', { autoComplete: 'off', placeholder: 'Molina de Segura' })}
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-1">
            <label htmlFor="nuevo-sector" className={LABEL}>Sector</label>
            <select id="nuevo-sector" value={form.sector} onChange={(e) => set('sector', e.target.value)} className={`${INPUT} border-slate-700`}>
              {SECTORES.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
          <div className="space-y-1">
            <label htmlFor="nuevo-fuente" className={LABEL}>¿De dónde lo has sacado?</label>
            <select id="nuevo-fuente" value={form.fuente} onChange={(e) => set('fuente', e.target.value)} className={`${INPUT} border-slate-700`}>
              {FUENTES.map((f) => <option key={f.valor} value={f.valor}>{f.texto}</option>)}
            </select>
          </div>
        </div>

        {campo('email', 'Email (opcional)', { type: 'email', inputMode: 'email', autoComplete: 'off', placeholder: 'nombre@empresa.com' })}

        <div className="space-y-1">
          <label htmlFor="nuevo-nota" className={LABEL}>Nota (opcional)</label>
          <textarea
            id="nuevo-nota"
            value={form.nota}
            onChange={(e) => set('nota', e.target.value)}
            rows={2}
            maxLength={500}
            placeholder="Anuncio destacado, dice que no tiene web…"
            className={`${INPUT} h-auto resize-none border-slate-700 py-2`}
          />
        </div>

        <div className="flex justify-end gap-2 pt-1">
          <button type="button" onClick={onClose} className={btn('ghost')}>Cancelar</button>
          <button type="submit" disabled={busy} aria-busy={busy} className={btn('primary')}>
            {busy && <SpinnerIcon className="h-4 w-4 animate-spin text-white" />}
            {busy ? 'Añadiendo…' : 'Añadir lead'}
          </button>
        </div>
      </form>
    </Modal>
  );
}

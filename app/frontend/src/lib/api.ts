import { API_URL } from './config';
import type {
  ApiStatus,
  Canal,
  GeneracionTipo,
  LaunchResult,
  LlamadaEstado,
  ModeloOportunidad,
  NuevoLead,
  RawLead,
} from '../types/lead';
import type { ResumenSemana } from '../types/semana';
import type { Pedido, ResultadoLista, ResumenListas } from '../types/lista';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, init);
  if (!res.ok) {
    let detail = res.statusText || 'Error';
    try {
      const body = (await res.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      /* la respuesta no era JSON */
    }
    throw new Error(detail);
  }
  return (await res.json()) as T;
}

const json = (method: string, body: unknown): RequestInit => ({
  method,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
});

export const api = {
  getLeads: () => request<RawLead[]>('/api/leads'),
  getStatus: () => request<ApiStatus>('/api/status'),
  getSemana: () => request<ResumenSemana>('/api/semana'),

  crearLead: (lead: NuevoLead) => request<{ id: number }>('/api/leads', json('POST', lead)),

  setSelection: (ids: number[], selected: boolean) =>
    request('/api/leads/select', json('PATCH', { ids, selected })),
  setAllSelection: (selected: boolean) =>
    request('/api/leads/select-all', json('PATCH', { selected })),
  selectNotEmailed: () =>
    request<{ selected?: number }>('/api/leads/select-not-emailed', { method: 'PATCH' }),

  setLlamada: (id: number, estado: LlamadaEstado) =>
    request(`/api/leads/${id}/llamada`, json('PATCH', { estado })),
  generar: (id: number, tipo: GeneracionTipo) =>
    request<{ guion?: string; maqueta?: string; publica?: string | null }>(`/api/leads/${id}/${tipo}`, { method: 'POST' }),

  getModelo: () => request<ModeloOportunidad>('/api/oportunidad'),
  calibrar: () => request<ModeloOportunidad>('/api/oportunidad/calibrar', { method: 'POST' }),
  restablecerModelo: () => request<ModeloOportunidad>('/api/oportunidad/calibrar', { method: 'DELETE' }),

  getListas: () => request<ResumenListas>('/api/listas'),
  simularLista: (pedido: Pedido) => request<ResultadoLista>('/api/listas/simular', json('POST', pedido)),
  crearLista: (pedido: Pedido) => request<ResultadoLista>('/api/listas', json('POST', pedido)),
  /** CSV de 10 leads para enseñar gratis a una agencia (no registra entrega). */
  async muestraLista(pedido: Pedido): Promise<{ blob: Blob; nombre: string }> {
    const res = await fetch(`${API_URL}/api/listas/muestra`, json('POST', pedido));
    if (!res.ok) {
      const body = (await res.json().catch(() => ({}))) as { detail?: string };
      throw new Error(body.detail || res.statusText || 'Error');
    }
    const nombre = /filename="([^"]+)"/.exec(res.headers.get('Content-Disposition') ?? '')?.[1] ?? 'muestra.csv';
    return { blob: await res.blob(), nombre };
  },

  launch: (canal: Canal) => request<LaunchResult>(`/api/${canal}/launch`, { method: 'POST' }),

  async getQrBlob(): Promise<Blob> {
    const res = await fetch(`${API_URL}/api/whatsapp/qr?t=${Date.now()}`);
    if (!res.ok) throw new Error('QR no disponible');
    return res.blob();
  },
};

export const maquetaUrl = (archivo: string) =>
  `${API_URL}/maquetas/${encodeURIComponent(archivo)}`;

export const listaUrl = (archivo: string) =>
  `${API_URL}/api/listas/archivo/${encodeURIComponent(archivo)}`;

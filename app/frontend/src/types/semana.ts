/** Respuesta de GET /api/semana (la calcula app/whatsApp_node/lib/semanal.js). */
export interface EnvioSemana {
  nombre: string;
  tipo: 'inicial' | 'seguimiento';
  fecha: string;
}

export interface RespuestaSemana {
  /** id del lead (null si ya no está en el CSV) y resultado marcado */
  id: number | null;
  llamada: string;
  nombre: string;
  baja: boolean;
  texto: string;
  fecha: string;
}

export interface SemanaHistorial {
  inicio: string;
  nuevos: number;
  seguimientos: number;
  respuestas: number;
}

export interface UltimaEjecucion {
  ok: boolean;
  fecha: string;
  motivo?: string;
  nuevos?: number;
  seguimientos?: number;
  semana?: number;
}

export interface ResumenSemana {
  semana: { inicio: string; fin: string };
  nuevos: { hechos: number; objetivo: number };
  seguimientos: { hechos: number; cupo: number; pendientes: number };
  /** Leads con móvil a los que aún no se ha escrito */
  candidatos: number;
  envios: EnvioSemana[];
  respuestas: RespuestaSemana[];
  historial: SemanaHistorial[];
  ultima: UltimaEjecucion | null;
}

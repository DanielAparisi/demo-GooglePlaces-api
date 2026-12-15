import { useCallback, useEffect, useState } from 'react';
import { api } from '../lib/api';
import type { ResumenSemana } from '../types/semana';

/** Estado de la semana de envíos. Se recarga solo cada minuto por si hay un envío en marcha. */
export function useSemana() {
  const [datos, setDatos] = useState<ResumenSemana | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [cargando, setCargando] = useState(true);

  const recargar = useCallback(async () => {
    setCargando(true);
    try {
      setDatos(await api.getSemana());
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Error desconocido');
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    void recargar();
    const t = setInterval(() => void recargar(), 60_000);
    return () => clearInterval(t);
  }, [recargar]);

  return { datos, error, cargando, recargar };
}

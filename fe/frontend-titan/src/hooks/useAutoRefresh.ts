import { useEffect, useRef } from "react";

// Vuelve a llamar el callback cada intervalMs y cuando la pestaña recupera el foco,
// para que las listas se actualicen solas sin que el usuario tenga que recargar.
export function useAutoRefresh(callback: () => void, intervalMs = 30000) {
  const callbackRef = useRef(callback);

  useEffect(() => {
    callbackRef.current = callback;
  }, [callback]);

  useEffect(() => {
    const id = setInterval(() => callbackRef.current(), intervalMs);

    const alCambiarVisibilidad = () => {
      if (document.visibilityState === "visible") callbackRef.current();
    };
    document.addEventListener("visibilitychange", alCambiarVisibilidad);

    return () => {
      clearInterval(id);
      document.removeEventListener("visibilitychange", alCambiarVisibilidad);
    };
  }, [intervalMs]);
}

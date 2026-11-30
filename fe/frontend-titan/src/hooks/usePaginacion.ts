import { useMemo, useState } from "react";

export function usePaginacion<T>(items: T[], porPagina = 10) {
  const [paginaSolicitada, setPagina] = useState(1);
  const totalPaginas = Math.max(1, Math.ceil(items.length / porPagina));
  const pagina = Math.min(paginaSolicitada, totalPaginas);

  const paginaActual = useMemo(() => {
    const inicio = (pagina - 1) * porPagina;
    return items.slice(inicio, inicio + porPagina);
  }, [items, pagina, porPagina]);

  return { paginaActual, pagina, setPagina, totalPaginas };
}

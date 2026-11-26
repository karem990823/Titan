interface PaginationProps {
  pagina: number;
  totalPaginas: number;
  onChange: (pagina: number) => void;
}

function Pagination({ pagina, totalPaginas, onChange }: PaginationProps) {
  if (totalPaginas <= 1) return null;

  return (
    <div className="flex items-center justify-between gap-gap-sm px-gap-sm py-gap-xs border-t border-outline-variant/20">
      <button
        onClick={() => onChange(pagina - 1)}
        disabled={pagina <= 1}
        className={`px-gap-sm py-1.5 rounded-lg font-label-sm text-label-sm uppercase tracking-wider transition-colors ${
          pagina <= 1 ? "text-on-surface-variant cursor-not-allowed" : "text-secondary hover:bg-surface-container-low"
        }`}
      >
        Anterior
      </button>
      <span className="font-body-sm text-body-sm text-on-surface-variant whitespace-nowrap">
        Página {pagina} de {totalPaginas}
      </span>
      <button
        onClick={() => onChange(pagina + 1)}
        disabled={pagina >= totalPaginas}
        className={`px-gap-sm py-1.5 rounded-lg font-label-sm text-label-sm uppercase tracking-wider transition-colors ${
          pagina >= totalPaginas ? "text-on-surface-variant cursor-not-allowed" : "text-secondary hover:bg-surface-container-low"
        }`}
      >
        Siguiente
      </button>
    </div>
  );
}

export default Pagination;

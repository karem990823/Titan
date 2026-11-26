import { useEffect, useRef, useState } from "react";
import { inputStyle } from "../../constants/color";

export interface Sugerencia {
  id: number | string;
  etiqueta: string;
  subetiqueta?: string;
}

interface AutocompleteProps {
  id?: string;
  value: string;
  onChange: (texto: string) => void;
  onSelect: (sugerencia: Sugerencia) => void;
  buscar: (texto: string) => Promise<Sugerencia[]>;
  placeholder?: string;
  minLength?: number;
  debounceMs?: number;
}

function Autocomplete({ id, value, onChange, onSelect, buscar, placeholder, minLength = 2, debounceMs = 300 }: AutocompleteProps) {
  const [sugerencias, setSugerencias] = useState<Sugerencia[]>([]);
  const [abierto, setAbierto] = useState(false);
  const [buscando, setBuscando] = useState(false);
  const contenedorRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (value.trim().length < minLength) {
      return;
    }
    let ignore = false;
    setBuscando(true);
    const timer = setTimeout(() => {
      buscar(value)
        .then((res) => { if (!ignore) { setSugerencias(res); setAbierto(true); } })
        .catch(() => { if (!ignore) setSugerencias([]); })
        .finally(() => { if (!ignore) setBuscando(false); });
    }, debounceMs);
    return () => { ignore = true; clearTimeout(timer); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [value, minLength, debounceMs]);

  useEffect(() => {
    const cerrarSiEsAfuera = (e: MouseEvent) => {
      if (contenedorRef.current && !contenedorRef.current.contains(e.target as Node)) {
        setAbierto(false);
      }
    };
    document.addEventListener("mousedown", cerrarSiEsAfuera);
    return () => document.removeEventListener("mousedown", cerrarSiEsAfuera);
  }, []);

  return (
    <div ref={contenedorRef} className="relative">
      <input
        id={id}
        type="text"
        autoComplete="off"
        value={value}
        placeholder={placeholder}
        onChange={(e) => { onChange(e.target.value); setAbierto(true); }}
        onFocus={() => { if (sugerencias.length) setAbierto(true); }}
        style={inputStyle}
      />
      {abierto && value.trim().length >= minLength && (buscando || sugerencias.length > 0) && (
        <ul className="absolute z-10 left-0 right-0 mt-1 bg-surface-container-lowest rounded-lg shadow-lg max-h-60 overflow-auto border border-outline-variant/30 p-0 m-0 list-none">
          {buscando && (
            <li className="px-gap-sm py-2 font-body-sm text-body-sm text-on-surface-variant normal-case">Buscando...</li>
          )}
          {!buscando && sugerencias.map((s) => (
            <li
              key={s.id}
              onMouseDown={() => { onSelect(s); setAbierto(false); }}
              className="px-gap-sm py-2 cursor-pointer hover:bg-surface-container-low font-body-sm text-body-sm text-on-surface normal-case"
            >
              {s.etiqueta}
              {s.subetiqueta && <span className="text-on-surface-variant"> · {s.subetiqueta}</span>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default Autocomplete;

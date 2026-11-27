import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { usePaginacion } from "./usePaginacion";

describe("usePaginacion", () => {
  it("con una lista vacía, hay 1 página y la página actual está vacía", () => {
    const { result } = renderHook(() => usePaginacion<number>([]));

    expect(result.current.pagina).toBe(1);
    expect(result.current.totalPaginas).toBe(1);
    expect(result.current.paginaActual).toEqual([]);
  });

  it("calcula el total de páginas y recorta la página actual según porPagina", () => {
    const items = Array.from({ length: 25 }, (_, i) => i + 1);
    const { result } = renderHook(() => usePaginacion(items, 10));

    expect(result.current.totalPaginas).toBe(3);
    expect(result.current.paginaActual).toEqual(items.slice(0, 10));
  });

  it("al cambiar de página, devuelve el recorte correcto", () => {
    const items = Array.from({ length: 25 }, (_, i) => i + 1);
    const { result } = renderHook(() => usePaginacion(items, 10));

    act(() => result.current.setPagina(3));

    expect(result.current.pagina).toBe(3);
    expect(result.current.paginaActual).toEqual(items.slice(20, 30));
  });

  it("si la lista se encoge y la página solicitada queda fuera de rango, se ajusta a la última página válida (mutación: Math.min)", () => {
    const items = Array.from({ length: 25 }, (_, i) => i + 1);
    const { result, rerender } = renderHook(({ items }) => usePaginacion(items, 10), {
      initialProps: { items },
    });

    act(() => result.current.setPagina(3));
    expect(result.current.pagina).toBe(3);

    rerender({ items: items.slice(0, 5) });

    expect(result.current.totalPaginas).toBe(1);
    expect(result.current.pagina).toBe(1);
    expect(result.current.paginaActual).toEqual(items.slice(0, 5));
  });
});

import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import Pagination from "./Pagination";

describe("Pagination", () => {
  it("no renderiza nada cuando solo hay una página", () => {
    const { container } = render(<Pagination pagina={1} totalPaginas={1} onChange={vi.fn()} />);

    expect(container).toBeEmptyDOMElement();
  });

  it("muestra la página actual y el total", () => {
    render(<Pagination pagina={2} totalPaginas={5} onChange={vi.fn()} />);

    expect(screen.getByText("Página 2 de 5")).toBeInTheDocument();
  });

  it('deshabilita "Anterior" en la primera página', () => {
    render(<Pagination pagina={1} totalPaginas={3} onChange={vi.fn()} />);

    expect(screen.getByRole("button", { name: "Anterior" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Siguiente" })).toBeEnabled();
  });

  it('deshabilita "Siguiente" en la última página (mutación: la comparación >=)', () => {
    render(<Pagination pagina={3} totalPaginas={3} onChange={vi.fn()} />);

    expect(screen.getByRole("button", { name: "Siguiente" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Anterior" })).toBeEnabled();
  });

  it("llama a onChange con la página anterior y la siguiente", () => {
    const onChange = vi.fn();
    render(<Pagination pagina={2} totalPaginas={5} onChange={onChange} />);

    fireEvent.click(screen.getByRole("button", { name: "Anterior" }));
    expect(onChange).toHaveBeenCalledWith(1);

    fireEvent.click(screen.getByRole("button", { name: "Siguiente" }));
    expect(onChange).toHaveBeenCalledWith(3);
  });
});

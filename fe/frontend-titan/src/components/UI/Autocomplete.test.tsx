import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import Autocomplete, { type Sugerencia } from "./Autocomplete";

function Wrapper({
  buscar,
  onSelect = vi.fn(),
  debounceMs,
}: {
  buscar: (texto: string) => Promise<Sugerencia[]>;
  onSelect?: (s: Sugerencia) => void;
  debounceMs?: number;
}) {
  const [value, setValue] = useState("");
  return (
    <Autocomplete
      value={value}
      onChange={setValue}
      onSelect={onSelect}
      buscar={buscar}
      placeholder="Buscar..."
      debounceMs={debounceMs ?? 10}
    />
  );
}

describe("Autocomplete", () => {
  it("no busca mientras el texto tiene menos de 2 caracteres (minLength por defecto)", async () => {
    const buscar = vi.fn().mockResolvedValue([]);
    render(<Wrapper buscar={buscar} />);

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "a" } });
    await new Promise((r) => setTimeout(r, 30));

    expect(buscar).not.toHaveBeenCalled();
  });

  it("busca tras el debounce y muestra las sugerencias con su subetiqueta", async () => {
    const buscar = vi.fn().mockResolvedValue([{ id: 1, etiqueta: "Carlos Perez", subetiqueta: "CC 123" }]);
    render(<Wrapper buscar={buscar} />);

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "carlos" } });

    await waitFor(() => expect(buscar).toHaveBeenCalledWith("carlos"));
    expect(await screen.findByText("Carlos Perez")).toBeInTheDocument();
    expect(screen.getByText(/CC 123/)).toBeInTheDocument();
  });

  it('muestra "Buscando..." mientras la promesa de buscar está pendiente', async () => {
    const buscar = vi.fn().mockReturnValue(new Promise(() => {}));
    render(<Wrapper buscar={buscar} />);

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "carlos" } });

    expect(await screen.findByText("Buscando...")).toBeInTheDocument();
  });

  it("al seleccionar una sugerencia llama a onSelect y cierra el listado", async () => {
    const buscar = vi.fn().mockResolvedValue([{ id: 7, etiqueta: "Laura Gomez" }]);
    const onSelect = vi.fn();
    render(<Wrapper buscar={buscar} onSelect={onSelect} />);

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "laura" } });
    const opcion = await screen.findByText("Laura Gomez");
    fireEvent.mouseDown(opcion);

    expect(onSelect).toHaveBeenCalledWith({ id: 7, etiqueta: "Laura Gomez" });
    expect(screen.queryByText("Laura Gomez")).not.toBeInTheDocument();
  });

  it("si buscar rechaza, no muestra sugerencias ni revienta", async () => {
    const buscar = vi.fn().mockRejectedValue(new Error("falló la red"));
    render(<Wrapper buscar={buscar} />);

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "carlos" } });

    await waitFor(() => expect(buscar).toHaveBeenCalled());
    await waitFor(() => expect(screen.queryByText("Buscando...")).not.toBeInTheDocument());
    expect(screen.queryByRole("list")).not.toBeInTheDocument();
  });

  it("cierra el listado al hacer click afuera del componente", async () => {
    const buscar = vi.fn().mockResolvedValue([{ id: 1, etiqueta: "Carlos Perez" }]);
    render(
      <div>
        <Wrapper buscar={buscar} />
        <button>afuera</button>
      </div>,
    );

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "carlos" } });
    await screen.findByText("Carlos Perez");

    fireEvent.mouseDown(screen.getByText("afuera"));

    expect(screen.queryByText("Carlos Perez")).not.toBeInTheDocument();
  });

  it("no vuelve a buscar si el texto baja de 2 caracteres tras haber buscado (mutación: minLength)", async () => {
    // Cubre la guarda `value.trim().length < minLength` del efecto de búsqueda.
    const buscar = vi.fn().mockResolvedValue([{ id: 1, etiqueta: "Carlos Perez" }]);
    render(<Wrapper buscar={buscar} />);

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "ca" } });
    await waitFor(() => expect(buscar).toHaveBeenCalledTimes(1));

    fireEvent.change(screen.getByRole("textbox"), { target: { value: "c" } });
    await new Promise((r) => setTimeout(r, 30));

    expect(buscar).toHaveBeenCalledTimes(1);
  });
});

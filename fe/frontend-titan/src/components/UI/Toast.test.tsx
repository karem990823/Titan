import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import Toast from "./Toast";

describe("Toast", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("muestra el mensaje", () => {
    render(<Toast message="Guardado correctamente." type="success" onClose={vi.fn()} />);

    expect(screen.getByText("Guardado correctamente.")).toBeInTheDocument();
  });

  it.each([
    ["success", "check_circle"],
    ["error", "error"],
    ["warning", "warning"],
  ] as const)("usa el ícono correcto para el tipo %s", (type, icono) => {
    render(<Toast message="m" type={type} onClose={vi.fn()} />);

    expect(screen.getByText(icono)).toBeInTheDocument();
  });

  it("llama a onClose al hacer click en la X", () => {
    const onClose = vi.fn();
    render(<Toast message="m" type="success" onClose={onClose} />);

    fireEvent.click(screen.getByText("×"));

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("se cierra solo a los 4 segundos (mutación: el temporizador)", () => {
    const onClose = vi.fn();
    render(<Toast message="m" type="success" onClose={onClose} />);

    vi.advanceTimersByTime(3999);
    expect(onClose).not.toHaveBeenCalled();

    vi.advanceTimersByTime(1);
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("limpia el temporizador al desmontarse, para no llamar a onClose después", () => {
    const onClose = vi.fn();
    const { unmount } = render(<Toast message="m" type="success" onClose={onClose} />);

    unmount();
    vi.advanceTimersByTime(10000);

    expect(onClose).not.toHaveBeenCalled();
  });
});

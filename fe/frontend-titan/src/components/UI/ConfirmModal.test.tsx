import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import ConfirmModal from "./ConfirmModal";

describe("ConfirmModal", () => {
  it("no renderiza nada cuando open es false", () => {
    render(
      <ConfirmModal open={false} title="Eliminar" message="¿Seguro?" onConfirm={vi.fn()} onCancel={vi.fn()} />,
    );

    expect(screen.queryByText("Eliminar")).not.toBeInTheDocument();
  });

  it("muestra título, mensaje y la etiqueta de confirmación por defecto", () => {
    render(
      <ConfirmModal open title="Eliminar pago" message="Esta acción no se puede deshacer." onConfirm={vi.fn()} onCancel={vi.fn()} />,
    );

    expect(screen.getByText("Eliminar pago")).toBeInTheDocument();
    expect(screen.getByText("Esta acción no se puede deshacer.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Confirmar" })).toBeInTheDocument();
  });

  it("usa la etiqueta de confirmación personalizada", () => {
    render(
      <ConfirmModal open title="t" message="m" confirmLabel="Eliminar" onConfirm={vi.fn()} onCancel={vi.fn()} />,
    );

    expect(screen.getByRole("button", { name: "Eliminar" })).toBeInTheDocument();
  });

  it("llama a onConfirm al hacer click en el botón de confirmar", () => {
    const onConfirm = vi.fn();
    render(<ConfirmModal open title="t" message="m" onConfirm={onConfirm} onCancel={vi.fn()} />);

    fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));

    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  it("llama a onCancel al hacer click en Cancelar", () => {
    const onCancel = vi.fn();
    render(<ConfirmModal open title="t" message="m" onConfirm={vi.fn()} onCancel={onCancel} />);

    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));

    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it("llama a onCancel al hacer click en el fondo oscuro, pero no al hacer click dentro del cuadro", () => {
    const onCancel = vi.fn();
    const { container } = render(<ConfirmModal open title="t" message="m" onConfirm={vi.fn()} onCancel={onCancel} />);

    fireEvent.click(screen.getByText("t"));
    expect(onCancel).not.toHaveBeenCalled();

    fireEvent.click(container.firstElementChild!);
    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});

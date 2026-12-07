import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import Field from "../components/UI/Field";

describe("Field", () => {
  it("muestra el asterisco solo cuando es obligatorio", () => {
    const { rerender } = render(
      <Field label="Nombre" required>
        <input />
      </Field>
    );
    expect(screen.getByText("*")).toBeTruthy();

    rerender(
      <Field label="Nombre">
        <input />
      </Field>
    );
    expect(screen.queryByText("*")).toBeNull();
  });

  it("respeta el id que ya trae el hijo y lo asocia al label", () => {
    render(
      <Field label="Correo">
        <input id="mi-correo" />
      </Field>
    );
    expect(screen.getByLabelText(/Correo/).id).toBe("mi-correo");
  });

  it("genera un id y asocia el label cuando el hijo no trae id", () => {
    render(
      <Field label="Cedula">
        <input />
      </Field>
    );
    const input = screen.getByLabelText(/Cedula/);
    expect(input.id).not.toBe("");
  });

  it("con varios hijos no asocia el label (fallback)", () => {
    const { container } = render(
      <Field label="Grupo">
        <input />
        <input />
      </Field>
    );
    expect(container.querySelector("label")!.getAttribute("for")).toBeNull();
  });

  it("muestra el mensaje de error cuando existe", () => {
    render(
      <Field label="Clave" error="Campo obligatorio">
        <input />
      </Field>
    );
    expect(screen.getByText("Campo obligatorio")).toBeTruthy();
  });
});

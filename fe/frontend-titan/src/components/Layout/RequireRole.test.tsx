import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import RequireRole from "./RequireRole";
import { useAuth } from "../../features/auth/useAuth";

vi.mock("../../features/auth/useAuth", () => ({
  useAuth: vi.fn(),
}));

const useAuthMock = vi.mocked(useAuth);

function renderConRuta(roles: Array<"Administrador" | "Instructor" | "Empresa">) {
  return render(
    <MemoryRouter initialEntries={["/privado"]}>
      <Routes>
        <Route
          path="/privado"
          element={
            <RequireRole roles={roles}>
              <p>Contenido privado</p>
            </RequireRole>
          }
        />
        <Route path="/login" element={<p>Página de login</p>} />
      </Routes>
    </MemoryRouter>,
  );
}

describe("RequireRole", () => {
  it("muestra Cargando mientras la autenticación está en curso", () => {
    useAuthMock.mockReturnValue({ usuario: null, cargando: true, login: vi.fn(), logout: vi.fn() });

    renderConRuta(["Administrador"]);

    expect(screen.getByText("Cargando...")).toBeInTheDocument();
  });

  it("redirige a /login si no hay usuario autenticado", () => {
    useAuthMock.mockReturnValue({ usuario: null, cargando: false, login: vi.fn(), logout: vi.fn() });

    renderConRuta(["Administrador"]);

    expect(screen.getByText("Página de login")).toBeInTheDocument();
  });

  it("muestra el contenido si el rol del usuario está permitido", () => {
    useAuthMock.mockReturnValue({
      usuario: { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "usuario", id_rol: 1, rol_nombre: "Administrador", id_empresa: null },
      cargando: false,
      login: vi.fn(),
      logout: vi.fn(),
    });

    renderConRuta(["Administrador", "Instructor"]);

    expect(screen.getByText("Contenido privado")).toBeInTheDocument();
  });

  it("muestra acceso no autorizado si el rol del usuario no está en la lista (mutación: includes)", () => {
    useAuthMock.mockReturnValue({
      usuario: { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "empresa", id_rol: 3, rol_nombre: "Empresa", id_empresa: null },
      cargando: false,
      login: vi.fn(),
      logout: vi.fn(),
    });

    renderConRuta(["Administrador"]);

    expect(screen.getByText("Acceso no autorizado")).toBeInTheDocument();
    expect(screen.queryByText("Contenido privado")).not.toBeInTheDocument();
  });

  it("muestra acceso no autorizado si el usuario no tiene rol asignado", () => {
    useAuthMock.mockReturnValue({
      usuario: { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "usuario", id_rol: null, rol_nombre: null, id_empresa: null },
      cargando: false,
      login: vi.fn(),
      logout: vi.fn(),
    });

    renderConRuta(["Administrador"]);

    expect(screen.getByText("Acceso no autorizado")).toBeInTheDocument();
  });
});

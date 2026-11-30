import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import Header from "./Header";
import { useAuth } from "../../features/auth/useAuth";

vi.mock("../../features/auth/useAuth", () => ({
  useAuth: vi.fn(),
}));

const useAuthMock = vi.mocked(useAuth);

describe("Header", () => {
  it("muestra el nombre, apellido y rol del usuario", () => {
    useAuthMock.mockReturnValue({
      usuario: { id_usuario: 1, nombre: "Ana", apellido: "Torres", correo: null, tipo_registro: "usuario", id_rol: 1, rol_nombre: "Administrador", id_empresa: null },
      cargando: false,
      login: vi.fn(),
      logout: vi.fn(),
    });

    render(<MemoryRouter><Header /></MemoryRouter>);

    expect(screen.getByText("Ana Torres")).toBeInTheDocument();
    expect(screen.getByText("Administrador")).toBeInTheDocument();
  });

  it("no revienta si el usuario no tiene apellido", () => {
    useAuthMock.mockReturnValue({
      usuario: { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "usuario", id_rol: 1, rol_nombre: "Administrador", id_empresa: null },
      cargando: false,
      login: vi.fn(),
      logout: vi.fn(),
    });

    render(<MemoryRouter><Header /></MemoryRouter>);

    expect(screen.getByText("Ana")).toBeInTheDocument();
  });

  it("al cerrar sesión llama a logout y navega a /login", () => {
    const logout = vi.fn();
    useAuthMock.mockReturnValue({
      usuario: { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "usuario", id_rol: 1, rol_nombre: "Administrador", id_empresa: null },
      cargando: false,
      login: vi.fn(),
      logout,
    });

    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <Routes>
          <Route path="/dashboard" element={<Header />} />
          <Route path="/login" element={<p>Página de login</p>} />
        </Routes>
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole("button", { name: /cerrar sesión/i }));

    expect(logout).toHaveBeenCalledTimes(1);
    expect(screen.getByText("Página de login")).toBeInTheDocument();
  });
});

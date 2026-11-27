import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import Sidebar from "./Sidebar";
import { useAuth } from "../../features/auth/useAuth";
import type { UsuarioAutenticado } from "../../types";

vi.mock("../../features/auth/useAuth", () => ({
  useAuth: vi.fn(),
}));

const useAuthMock = vi.mocked(useAuth);

function usuarioCon(rol_nombre: UsuarioAutenticado["rol_nombre"]): UsuarioAutenticado {
  return { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "usuario", id_rol: 1, rol_nombre, id_empresa: null };
}

function renderSidebar(rol: UsuarioAutenticado["rol_nombre"], ruta = "/dashboard") {
  useAuthMock.mockReturnValue({ usuario: usuarioCon(rol), cargando: false, login: vi.fn(), logout: vi.fn() });
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <Sidebar />
    </MemoryRouter>,
  );
}

describe("Sidebar", () => {
  it("una Empresa ve Calendario y el grupo Mi empresa, pero no Inicio ni Académico", () => {
    renderSidebar("Empresa", "/calendario");

    expect(screen.getByRole("link", { name: /calendario/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /mi empresa/i })).toBeInTheDocument();
    expect(screen.queryByText("Inicio")).not.toBeInTheDocument();
    expect(screen.queryByText("Académico")).not.toBeInTheDocument();
  });

  it("un Administrador ve Inicio, Calendario, Reportes y los grupos Académico y Administración, pero no Mi empresa", () => {
    renderSidebar("Administrador");

    expect(screen.getByRole("link", { name: /inicio/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /calendario/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /reportes/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /académico/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /administración/i })).toBeInTheDocument();
    expect(screen.queryByText("Mi empresa")).not.toBeInTheDocument();
  });

  it("un Instructor no ve el grupo Administración (solo de Administrador)", () => {
    renderSidebar("Instructor");

    expect(screen.getByRole("button", { name: /académico/i })).toBeInTheDocument();
    expect(screen.queryByText("Administración")).not.toBeInTheDocument();
  });

  it("los grupos empiezan colapsados y se expanden al hacer click, mostrando sus enlaces", () => {
    renderSidebar("Administrador");

    const botonAcademico = screen.getByRole("button", { name: /académico/i });
    expect(botonAcademico).toHaveAttribute("aria-expanded", "false");
    expect(screen.queryByText("Programar curso")).not.toBeInTheDocument();

    fireEvent.click(botonAcademico);

    expect(botonAcademico).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByText("Programar curso")).toBeInTheDocument();
    expect(screen.getByText("Evaluaciones")).toBeInTheDocument();
  });

  it("clickear de nuevo el botón del grupo lo vuelve a colapsar", () => {
    renderSidebar("Administrador");

    const botonAcademico = screen.getByRole("button", { name: /académico/i });
    fireEvent.click(botonAcademico);
    expect(screen.getByText("Programar curso")).toBeInTheDocument();

    fireEvent.click(botonAcademico);

    expect(screen.queryByText("Programar curso")).not.toBeInTheDocument();
  });

  it("si la ruta activa está dentro de un grupo, ese grupo arranca expandido (mutación: pathname.startsWith)", () => {
    renderSidebar("Administrador", "/academico/incidentes");

    expect(screen.getByRole("button", { name: /académico/i })).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByText("Incidentes")).toBeInTheDocument();
    // El otro grupo, sin relación con la ruta activa, sigue colapsado.
    expect(screen.getByRole("button", { name: /administración/i })).toHaveAttribute("aria-expanded", "false");
  });

  it("sin usuario autenticado no muestra ningún enlace de navegación", () => {
    useAuthMock.mockReturnValue({ usuario: null, cargando: false, login: vi.fn(), logout: vi.fn() });
    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>,
    );

    expect(screen.queryByRole("link")).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /académico/i })).not.toBeInTheDocument();
  });
});

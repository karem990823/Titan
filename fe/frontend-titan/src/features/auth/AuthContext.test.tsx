import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { AuthProvider } from "./AuthContext";
import { useAuth } from "./useAuth";
import { apiFetch, clearToken, getToken, setToken } from "../../api/client";

vi.mock("../../api/client", () => ({
  apiFetch: vi.fn(),
  getToken: vi.fn(),
  setToken: vi.fn(),
  clearToken: vi.fn(),
}));

const apiFetchMock = vi.mocked(apiFetch);
const getTokenMock = vi.mocked(getToken);
const setTokenMock = vi.mocked(setToken);
const clearTokenMock = vi.mocked(clearToken);

const USUARIO = { id_usuario: 1, nombre: "Ana", apellido: null, correo: null, tipo_registro: "usuario" as const, id_rol: 1, rol_nombre: "Administrador" as const, id_empresa: null };

function Sonda() {
  const { usuario, cargando, login, logout } = useAuth();
  return (
    <div>
      <p>cargando: {String(cargando)}</p>
      <p>usuario: {usuario ? usuario.nombre : "ninguno"}</p>
      <button onClick={() => login("ana@test.com", "123")}>login</button>
      <button onClick={logout}>logout</button>
    </div>
  );
}

function renderConProveedor() {
  return render(
    <AuthProvider>
      <Sonda />
    </AuthProvider>,
  );
}

describe("AuthProvider / useAuth", () => {
  it("sin token guardado, termina de cargar sin usuario y sin llamar a la API", async () => {
    getTokenMock.mockReturnValue(null);

    renderConProveedor();

    await waitFor(() => expect(screen.getByText("cargando: false")).toBeInTheDocument());
    expect(screen.getByText("usuario: ninguno")).toBeInTheDocument();
    expect(apiFetchMock).not.toHaveBeenCalled();
  });

  it("con token guardado y /me exitoso, carga el usuario", async () => {
    getTokenMock.mockReturnValue("token-valido");
    apiFetchMock.mockResolvedValue({ success: true, message: "ok", data: USUARIO });

    renderConProveedor();

    await waitFor(() => expect(screen.getByText("usuario: Ana")).toBeInTheDocument());
    expect(screen.getByText("cargando: false")).toBeInTheDocument();
  });

  it("con token guardado pero /me responde success:false, limpia el token (mutación: el if de success)", async () => {
    getTokenMock.mockReturnValue("token-invalido");
    apiFetchMock.mockResolvedValue({ success: false, message: "no", data: null });

    renderConProveedor();

    await waitFor(() => expect(screen.getByText("cargando: false")).toBeInTheDocument());
    expect(screen.getByText("usuario: ninguno")).toBeInTheDocument();
    expect(clearTokenMock).toHaveBeenCalledTimes(1);
  });

  it("si /me rechaza (token vencido o inválido), limpia el token", async () => {
    getTokenMock.mockReturnValue("token-vencido");
    apiFetchMock.mockRejectedValue(new Error("401"));

    renderConProveedor();

    await waitFor(() => expect(screen.getByText("cargando: false")).toBeInTheDocument());
    expect(clearTokenMock).toHaveBeenCalledTimes(1);
    expect(screen.getByText("usuario: ninguno")).toBeInTheDocument();
  });

  it("login guarda el token y actualiza el usuario", async () => {
    getTokenMock.mockReturnValue(null);
    apiFetchMock.mockResolvedValue({
      success: true,
      message: "ok",
      data: { access_token: "nuevo-token", usuario: USUARIO },
    });
    renderConProveedor();
    await waitFor(() => expect(screen.getByText("cargando: false")).toBeInTheDocument());

    fireEvent.click(screen.getByRole("button", { name: "login" }));

    await waitFor(() => expect(screen.getByText("usuario: Ana")).toBeInTheDocument());
    expect(setTokenMock).toHaveBeenCalledWith("nuevo-token");
  });

  it("logout limpia el token y el usuario", async () => {
    getTokenMock.mockReturnValue("token-valido");
    apiFetchMock.mockResolvedValue({ success: true, message: "ok", data: USUARIO });
    renderConProveedor();
    await waitFor(() => expect(screen.getByText("usuario: Ana")).toBeInTheDocument());

    fireEvent.click(screen.getByRole("button", { name: "logout" }));

    expect(screen.getByText("usuario: ninguno")).toBeInTheDocument();
    expect(clearTokenMock).toHaveBeenCalledTimes(1);
  });

  it("useAuth fuera de AuthProvider lanza un error claro", () => {
    const ConsumidorSuelto = () => {
      useAuth();
      return null;
    };
    expect(() => render(<ConsumidorSuelto />)).toThrow("useAuth debe usarse dentro de <AuthProvider>");
  });
});

import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import VerificarCertificado from "./VerificarCertificado";
import { apiFetch } from "../../api/client";

vi.mock("../../api/client", () => ({
  apiFetch: vi.fn(),
}));

const apiFetchMock = vi.mocked(apiFetch);

function renderConCodigo(codigo: string) {
  return render(
    <MemoryRouter initialEntries={[`/certificados/verificar/${codigo}`]}>
      <Routes>
        <Route path="/certificados/verificar/:codigo" element={<VerificarCertificado />} />
      </Routes>
    </MemoryRouter>,
  );
}

describe("VerificarCertificado", () => {
  it("muestra el certificado como válido cuando está vigente", async () => {
    apiFetchMock.mockResolvedValue({
      success: true,
      message: "ok",
      error: null,
      data: {
        id_certificado: 2,
        nombre_completo: "Juan Perez",
        curso_nombre: "Trabajador Autorizado",
        codigo: "CERT-002",
        fecha_emision: "2026-01-01",
        fecha_vencimiento: "2027-01-01",
        vigente: true,
      },
    });

    renderConCodigo("CERT-002");

    expect(await screen.findByText("Certificado válido")).toBeInTheDocument();
    expect(screen.getByText("Juan Perez")).toBeInTheDocument();
    expect(screen.getByText("Trabajador Autorizado")).toBeInTheDocument();
    expect(apiFetchMock).toHaveBeenCalledWith(expect.stringContaining("/publico/verificar/CERT-002"));
  });

  it("muestra el certificado como vencido cuando no está vigente", async () => {
    apiFetchMock.mockResolvedValue({
      success: true,
      message: "ok",
      error: null,
      data: {
        id_certificado: 3,
        nombre_completo: "Laura Gomez",
        curso_nombre: "Trabajador Autorizado",
        codigo: "CERT-003",
        fecha_emision: "2020-01-01",
        fecha_vencimiento: "2021-01-01",
        vigente: false,
      },
    });

    renderConCodigo("CERT-003");

    expect(await screen.findByText("Certificado vencido")).toBeInTheDocument();
  });

  it("muestra el mensaje de código no válido cuando el certificado no existe", async () => {
    apiFetchMock.mockRejectedValue(new Error("No existe un certificado con esos datos"));

    renderConCodigo("CERT-NOEXISTE");

    expect(await screen.findByText("Certificado no válido")).toBeInTheDocument();
    expect(screen.getByText("CERT-NOEXISTE")).toBeInTheDocument();
  });
});

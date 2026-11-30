import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { apiFetch } from "../../api/client";
import { API_CERTIFICADOS } from "../../constants/color";
import type { ApiResponse, CertificadoPublico } from "../../types";
import logo from "../../assets/logo.webp";

function VerificarCertificado() {
  const { codigo } = useParams<{ codigo: string }>();
  const [certificado, setCertificado] = useState<CertificadoPublico | null>(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!codigo) return;
    apiFetch<ApiResponse<CertificadoPublico>>(`${API_CERTIFICADOS}/publico/verificar/${codigo}`)
      .then((res) => setCertificado(res.data))
      .catch((err) => setError(err instanceof Error ? err.message : "No se pudo verificar el certificado."))
      .finally(() => setCargando(false));
  }, [codigo]);

  return (
    <div className="min-h-screen bg-surface-container-low flex flex-col items-center justify-center p-gap-lg">
      <img src={logo} alt="TITAN-ES" className="w-full max-w-[200px] object-contain mb-gap-lg" />

      <div className="bg-surface-container-lowest rounded-xl p-gap-xl w-full max-w-md text-center">
        {cargando ? (
          <p className="font-body-md text-body-md text-on-surface-variant m-0">Verificando certificado...</p>
        ) : error || !certificado ? (
          <>
            <span className="material-symbols-outlined text-5xl text-error mb-gap-sm block">cancel</span>
            <p className="font-headline-sm text-headline-sm text-on-surface m-0 mb-gap-2xs">Certificado no válido</p>
            <p className="font-body-sm text-body-sm text-on-surface-variant m-0">
              El código <strong>{codigo}</strong> no corresponde a ningún certificado emitido por TITAN-ES.
            </p>
          </>
        ) : (
          <>
            <span
              className={`material-symbols-outlined text-5xl mb-gap-sm block ${
                certificado.vigente ? "text-green-600" : "text-error"
              }`}
            >
              {certificado.vigente ? "verified" : "error"}
            </span>
            <p className="font-headline-sm text-headline-sm text-on-surface m-0 mb-gap-lg">
              {certificado.vigente ? "Certificado válido" : "Certificado vencido"}
            </p>

            <div className="text-left flex flex-col gap-gap-sm">
              <div>
                <p className="font-label-sm text-label-sm text-on-surface-variant uppercase m-0">Certifica a</p>
                <p className="font-headline-sm text-headline-sm text-on-surface m-0 normal-case">
                  {certificado.nombre_completo}
                </p>
              </div>
              <div>
                <p className="font-label-sm text-label-sm text-on-surface-variant uppercase m-0">Curso</p>
                <p className="font-body-md text-body-md text-on-surface m-0 normal-case">{certificado.curso_nombre}</p>
              </div>
              <div className="flex gap-gap-lg">
                <div>
                  <p className="font-label-sm text-label-sm text-on-surface-variant uppercase m-0">Emitido</p>
                  <p className="font-body-sm text-body-sm text-on-surface m-0">{certificado.fecha_emision}</p>
                </div>
                <div>
                  <p className="font-label-sm text-label-sm text-on-surface-variant uppercase m-0">Vigente hasta</p>
                  <p className="font-body-sm text-body-sm text-on-surface m-0">{certificado.fecha_vencimiento}</p>
                </div>
              </div>
              <div>
                <p className="font-label-sm text-label-sm text-on-surface-variant uppercase m-0">Código</p>
                <p className="font-body-sm text-body-sm text-on-surface-variant m-0">{certificado.codigo}</p>
              </div>
            </div>
          </>
        )}
      </div>

      <Link to="/certificados" className="font-label-lg text-label-lg text-secondary mt-gap-lg no-underline">
        Ir a la consulta pública de certificados
      </Link>
    </div>
  );
}

export default VerificarCertificado;

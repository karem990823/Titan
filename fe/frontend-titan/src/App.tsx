import { useState } from "react";
import "./App.css";
import { Routes, Route, Navigate, Outlet } from "react-router-dom";
import type { ToastState, ToastType } from "./types";
import { useAuth } from "./features/auth/useAuth";

// Layout & UI
import Sidebar from "./components/Layout/Sidebar";
import Toast from "./components/UI/Toast";
import Header from "./components/Layout/Header";
import RequireRole from "./components/Layout/RequireRole";

// Público y autenticación
import LandingPage from "./features/publico/LandingPage";
import ConsultaCertificado from "./features/publico/ConsultaCertificado";
import VerificarCertificado from "./features/publico/VerificarCertificado";
import LoginPage from "./features/auth/LoginPage";
import OlvidePassword from "./features/auth/OlvidePassword";
import CrearPassword from "./features/auth/CrearPassword";

// Académico (Administrador / Instructor)
import Calendario from "./features/academico/Calendario";
import ProgramarCurso from "./features/academico/ProgramarCurso";
import InscribirParticipante from "./features/academico/InscribirParticipante";
import Dashboard from "./features/academico/Dashboard";
import Evaluaciones from "./features/academico/Evaluaciones";
import EditarEvaluacion from "./features/academico/EditarEvaluacion";
import Resultados from "./features/academico/Resultados";
import Salud from "./features/academico/Salud";
import Asistencia from "./features/academico/Asistencia";
import Incidentes from "./features/academico/Incidentes";

// Empresa
import RegistrarTrabajador from "./features/empresa/RegistrarTrabajador";
import DocumentosTrabajador from "./features/empresa/DocumentosTrabajador";
import InscribirTrabajador from "./features/empresa/InscribirTrabajador";
import MisCertificados from "./features/empresa/MisCertificados";
import CompanyAlerts from "./features/empresa/CompanyAlerts";

// Administrador
import UsuariosAdmin from "./features/admin/UsuariosAdmin";
import GestionTrabajadores from "./features/admin/GestionTrabajadores";
import Alertas from "./features/admin/Alertas";
import Facturacion from "./features/admin/Facturacion";
import Inventario from "./features/admin/Inventario";
import Reportes from "./features/admin/Reportes";

function RedirectHome() {
  const { usuario } = useAuth();
  const destino = usuario?.rol_nombre === "Empresa" ? "/empresa/trabajadores" : "/dashboard";
  return <Navigate to={destino} replace />;
}

function AuthenticatedShell() {
  return (
    <div className="flex min-h-screen bg-gradient-to-br from-surface-container-low via-surface to-secondary-container/40 font-body-md text-body-md text-on-surface">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-gap-lg md:p-gap-xl">
        <Header />
        <Outlet />
      </main>
    </div>
  );
}

function App() {
  const [toast, setToast] = useState<ToastState | null>(null);

  const showToast = (message: string, type: ToastType) => setToast({ message, type });

  return (
    <>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/certificados" element={<ConsultaCertificado />} />
        <Route path="/certificados/verificar/:codigo" element={<VerificarCertificado />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/olvide-password" element={<OlvidePassword />} />
        <Route path="/crear-password" element={<CrearPassword />} />

        <Route element={<AuthenticatedShell />}>
          <Route
            path="/dashboard"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Dashboard />
              </RequireRole>
            }
          />
          <Route
            path="/calendario"
            element={
              <RequireRole roles={["Administrador", "Instructor", "Empresa"]}>
                <Calendario onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/programar"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <ProgramarCurso onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/inscribir"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <InscribirParticipante onToast={showToast} />
              </RequireRole>
            }
          />

          <Route
            path="/academico/evaluaciones"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Evaluaciones onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/academico/evaluaciones/:idEvaluacion"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <EditarEvaluacion onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/academico/resultados"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Resultados onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/academico/salud"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Salud onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/academico/asistencia"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Asistencia onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/academico/incidentes"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Incidentes onToast={showToast} />
              </RequireRole>
            }
          />

          <Route
            path="/empresa/trabajadores"
            element={
              <RequireRole roles={["Empresa"]}>
                <RegistrarTrabajador onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/empresa/documentos"
            element={
              <RequireRole roles={["Empresa"]}>
                <DocumentosTrabajador onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/empresa/inscribir"
            element={
              <RequireRole roles={["Empresa"]}>
                <InscribirTrabajador onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/empresa/certificados"
            element={
              <RequireRole roles={["Empresa"]}>
                <MisCertificados onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/empresa/alertas"
            element={
              <RequireRole roles={["Empresa"]}>
                <CompanyAlerts onToast={showToast} />
              </RequireRole>
            }
          />

          <Route
            path="/admin/usuarios"
            element={
              <RequireRole roles={["Administrador"]}>
                <UsuariosAdmin onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/admin/trabajadores"
            element={
              <RequireRole roles={["Administrador"]}>
                <GestionTrabajadores onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/admin/alertas"
            element={
              <RequireRole roles={["Administrador"]}>
                <Alertas onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/admin/facturacion"
            element={
              <RequireRole roles={["Administrador"]}>
                <Facturacion onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/admin/inventario"
            element={
              <RequireRole roles={["Administrador"]}>
                <Inventario onToast={showToast} />
              </RequireRole>
            }
          />
          <Route
            path="/admin/reportes"
            element={
              <RequireRole roles={["Administrador", "Instructor"]}>
                <Reportes onToast={showToast} />
              </RequireRole>
            }
          />

          <Route path="*" element={<RedirectHome />} />
        </Route>
      </Routes>
      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </>
  );
}

export default App;

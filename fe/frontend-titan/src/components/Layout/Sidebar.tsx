import { useEffect, useState } from "react";
import { NavLink, useLocation } from "react-router-dom";
import logo from "../../assets/logo.webp";
import { useAuth } from "../../features/auth/useAuth";
import type { RolNombre } from "../../types";

interface NavLeaf {
  to: string;
  label: string;
  icon: string;
  roles: RolNombre[];
}

interface NavGroup {
  label: string;
  icon: string;
  roles: RolNombre[];
  children: NavLeaf[];
}

type NavEntry = NavLeaf | NavGroup;

function esGrupo(entry: NavEntry): entry is NavGroup {
  return "children" in entry;
}

const NAV_ITEMS: NavEntry[] = [
  { to: "/dashboard", label: "Inicio", icon: "home", roles: ["Administrador", "Instructor"] },
  { to: "/calendario", label: "Calendario", icon: "calendar_month", roles: ["Administrador", "Instructor", "Empresa"] },
  {
    label: "Académico",
    icon: "school",
    roles: ["Administrador", "Instructor"],
    children: [
      { to: "/programar", label: "Programar curso", icon: "post_add", roles: ["Administrador", "Instructor"] },
      { to: "/inscribir", label: "Inscribir participante", icon: "assignment_ind", roles: ["Administrador", "Instructor"] },
      { to: "/academico/evaluaciones", label: "Evaluaciones", icon: "quiz", roles: ["Administrador", "Instructor"] },
      { to: "/academico/resultados", label: "Resultados", icon: "bar_chart", roles: ["Administrador", "Instructor"] },
      { to: "/academico/salud", label: "Salud ocupacional", icon: "medical_services", roles: ["Administrador", "Instructor"] },
      { to: "/academico/asistencia", label: "Asistencia", icon: "fact_check", roles: ["Administrador", "Instructor"] },
      { to: "/academico/incidentes", label: "Incidentes", icon: "warning", roles: ["Administrador", "Instructor"] },
    ],
  },
  { to: "/admin/reportes", label: "Reportes", icon: "monitoring", roles: ["Administrador", "Instructor"] },
  {
    label: "Mi empresa",
    icon: "domain",
    roles: ["Empresa"],
    children: [
      { to: "/empresa/trabajadores", label: "Mis trabajadores", icon: "engineering", roles: ["Empresa"] },
      { to: "/empresa/documentos", label: "Documentos", icon: "folder", roles: ["Empresa"] },
      { to: "/empresa/inscribir", label: "Inscribir trabajador", icon: "assignment_ind", roles: ["Empresa"] },
      { to: "/empresa/certificados", label: "Mis certificados", icon: "workspace_premium", roles: ["Empresa"] },
      { to: "/empresa/alertas", label: "Alertas", icon: "notifications", roles: ["Empresa"] },
    ],
  },
  {
    label: "Administración",
    icon: "admin_panel_settings",
    roles: ["Administrador"],
    children: [
      { to: "/admin/usuarios", label: "Usuarios", icon: "manage_accounts", roles: ["Administrador"] },
      { to: "/admin/trabajadores", label: "Trabajadores", icon: "engineering", roles: ["Administrador"] },
      { to: "/admin/alertas", label: "Alertas", icon: "notifications", roles: ["Administrador"] },
      { to: "/admin/facturacion", label: "Facturación", icon: "payments", roles: ["Administrador"] },
      { to: "/admin/inventario", label: "Inventario", icon: "inventory_2", roles: ["Administrador"] },
    ],
  },
];

const linkClasses = (isActive: boolean) =>
  `flex items-center gap-gap-xs px-gap-sm py-2.5 rounded-lg font-body-md text-body-md transition-colors ${
    isActive
      ? "bg-primary-container text-on-primary font-semibold"
      : "text-surface-bright/80 hover:bg-surface-bright/10 hover:text-surface-bright"
  }`;

function Sidebar() {
  const { usuario } = useAuth();
  const { pathname } = useLocation();
  const [gruposAbiertos, setGruposAbiertos] = useState<Record<string, boolean>>({});

  const rol = usuario?.rol_nombre;
  const items = NAV_ITEMS.filter((item) => rol && item.roles.includes(rol));

  useEffect(() => {
    for (const item of items) {
      if (esGrupo(item) && item.children.some((hijo) => pathname.startsWith(hijo.to))) {
        setGruposAbiertos((prev) => ({ ...prev, [item.label]: true }));
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pathname]);

  return (
    <aside className="w-64 min-h-screen shrink-0 bg-gradient-to-b from-on-secondary-fixed via-on-secondary-fixed-variant to-on-secondary-fixed flex flex-col shadow-xl">
      <div className="p-gap-lg flex flex-col items-center gap-gap-2xs border-b border-surface-bright/10">
        <img src={logo} alt="TITAN-ES" className="w-full max-w-[160px] object-contain" />
        <p className="font-label-sm text-label-sm text-secondary-fixed text-center leading-relaxed">
          Centro de Entrenamiento
          <br />
          Trabajo Seguro en Alturas
        </p>
      </div>

      <nav className="flex-1 overflow-y-auto p-gap-sm flex flex-col gap-1">
        {items.map((item) => {
          if (!esGrupo(item)) {
            return (
              <NavLink key={item.to} to={item.to} className={({ isActive }) => linkClasses(isActive)}>
                <span className="material-symbols-outlined text-xl">{item.icon}</span>
                {item.label}
              </NavLink>
            );
          }

          const hijos = item.children.filter((hijo) => rol && hijo.roles.includes(rol));
          const abierto = gruposAbiertos[item.label] ?? false;

          return (
            <div key={item.label}>
              <button
                type="button"
                onClick={() => setGruposAbiertos((prev) => ({ ...prev, [item.label]: !abierto }))}
                aria-expanded={abierto}
                className="w-full flex items-center gap-gap-xs px-gap-sm py-2.5 rounded-lg font-body-md text-body-md text-surface-bright/80 hover:bg-surface-bright/10 hover:text-surface-bright transition-colors"
              >
                <span className="material-symbols-outlined text-xl">{item.icon}</span>
                <span className="flex-1 text-left">{item.label}</span>
                <span
                  className="material-symbols-outlined text-xl transition-transform"
                  style={{ transform: abierto ? "rotate(180deg)" : "none" }}
                >
                  expand_more
                </span>
              </button>
              {abierto && (
                <div className="flex flex-col gap-1 pl-gap-lg mt-1">
                  {hijos.map((hijo) => (
                    <NavLink key={hijo.to} to={hijo.to} className={({ isActive }) => linkClasses(isActive)}>
                      <span className="material-symbols-outlined text-xl">{hijo.icon}</span>
                      {hijo.label}
                    </NavLink>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </nav>

      <div className="p-gap-md text-center font-label-sm text-label-sm text-surface-bright/40 border-t border-surface-bright/10">
        TITAN-ES v1.0
        <br />
        2026
      </div>
    </aside>
  );
}

export default Sidebar;

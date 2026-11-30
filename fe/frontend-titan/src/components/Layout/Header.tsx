import { useNavigate } from "react-router-dom";
import { useAuth } from "../../features/auth/useAuth";

// Misma foto de la portada: si no carga, queda el degradado azul-rojo de fondo.
const IMG_HEADER =
  "https://lh3.googleusercontent.com/aida-public/AB6AXuCzy-LeGfWrbQaEjQIIiXU5dW7Av-RZxjzawthR8p9HbMMZeC-Ak3ggQ6uwzKMzgAMK73WmDLjA1zZ9oS6CUjTcj4gt7wBUxwfaSC2DwiGOyAq2FkOeRDpwqRsl5o0JNRrmf1ZsfNpUpsfd8jagvaPlgMpjJvEa5maIkRUWlxOkmHCbTVMk9JVBXhXMuHbG6oacRy3gGfsy3Ea66ObUXGqCbik-YdXWwJuZjHl7_-20BWgU5Oc1e3Ax";

function Header() {
  const { usuario, logout } = useAuth();
  const navigate = useNavigate();

  const fecha = new Date().toLocaleDateString("es-CO", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div
      className="rounded-xl px-gap-lg py-gap-md mb-gap-lg flex items-center justify-between flex-wrap gap-gap-sm shadow-lg"
      style={{
        backgroundImage: `linear-gradient(105deg, rgba(0,28,56,0.95) 0%, rgba(27,58,107,0.88) 60%, rgba(185,28,28,0.78) 100%), url('${IMG_HEADER}')`,
        backgroundSize: "cover",
        backgroundPosition: "center",
      }}
    >
      <div>
        <h2 className="font-headline-sm text-headline-sm uppercase text-white m-0">TITAN-ES</h2>
        <p className="font-body-sm text-body-sm text-secondary-fixed m-0 capitalize">{fecha}</p>
      </div>

      <div className="flex items-center gap-gap-md">
        <div className="text-right">
          <p className="font-label-lg text-label-lg text-white m-0">
            {usuario?.nombre} {usuario?.apellido || ""}
          </p>
          <p className="font-label-sm text-label-sm text-primary-fixed-dim m-0 uppercase">{usuario?.rol_nombre}</p>
        </div>
        <button
          onClick={handleLogout}
          className="inline-flex items-center gap-gap-2xs px-gap-sm py-2 rounded-lg border border-white/40 text-white hover:bg-white/15 transition-colors font-label-lg text-label-lg uppercase tracking-wider"
        >
          <span className="material-symbols-outlined text-lg">logout</span>
          Cerrar sesión
        </button>
      </div>
    </div>
  );
}

export default Header;

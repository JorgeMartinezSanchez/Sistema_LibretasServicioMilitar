import { useEffect, useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { LogoutButton } from "@/features/auth/logout";
import { useSession } from "@/entities/session";
import { ROLE_LABELS, ROLES } from "@/entities/user";
import logoImg from "@/shared/assets/logo.png";
import { ADMIN_ROUTES } from "@/shared/config";
import { DataSourceBadge } from "@/shared/ui";
import "./AdminLayout.css";

const NAV_ITEMS = [
  { to: ADMIN_ROUTES.USERS, label: "Usuarios y roles", roles: [ROLES.ADMIN] },
  { to: ADMIN_ROUTES.METRICS, label: "Métricas", roles: [ROLES.ADMIN, ROLES.SUPERVISOR] },
  { to: ADMIN_ROUTES.AUDIT, label: "Auditoría", roles: [ROLES.ADMIN, ROLES.SUPERVISOR] },
];

/** Estructura del panel: menú lateral (desplegable en móvil) + contenido. */
export function AdminLayout() {
  const { user } = useSession();
  const [menuOpen, setMenuOpen] = useState(false);
  // Esc cierra el menú móvil
  useEffect(() => {
    if (!menuOpen) return;
    const onKey = (e) => e.key === "Escape" && setMenuOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [menuOpen]);

  const items = NAV_ITEMS.filter((item) => item.roles.includes(user?.role));

  return (
    <div className="admin-layout">
      <a href="#admin-main" className="admin-layout__skip">
        Saltar al contenido
      </a>

      <header className="admin-topbar">
        <button
          type="button"
          className="admin-topbar__menu"
          aria-expanded={menuOpen}
          aria-controls="admin-sidebar"
          onClick={() => setMenuOpen((v) => !v)}
        >
          <span aria-hidden="true">☰</span>
          <span className="ui-visually-hidden">Menú</span>
        </button>
        <span className="admin-topbar__title">Panel de administración</span>
        <DataSourceBadge />
      </header>

      <aside id="admin-sidebar" className={`admin-sidebar ${menuOpen ? "admin-sidebar--open" : ""}`}>
        <div className="admin-sidebar__brand">
          <img src={logoImg} alt="" />
          <div>
            <strong>Libretas</strong>
            <span>Servicio Militar</span>
          </div>
        </div>
        <DataSourceBadge className="admin-sidebar__source" />
        <nav aria-label="Secciones del panel">
          <ul className="admin-sidebar__nav">
            {items.map((item) => (
              <li key={item.to}>
                <NavLink to={item.to} onClick={() => setMenuOpen(false)} className={({ isActive }) => (isActive ? "is-active" : undefined)}>
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        {user && (
          <div className="admin-sidebar__user">
            <span className="admin-sidebar__user-name">{user.full_name || user.username}</span>
            <span className="admin-sidebar__user-role">{ROLE_LABELS[user.role] ?? user.role}</span>
            <LogoutButton className="admin-sidebar__logout" />
          </div>
        )}
      </aside>
      {menuOpen && <div className="admin-layout__backdrop" onClick={() => setMenuOpen(false)} aria-hidden="true" />}

      <main id="admin-main" className="admin-main" tabIndex={-1}>
        <Outlet />
      </main>
    </div>
  );
}

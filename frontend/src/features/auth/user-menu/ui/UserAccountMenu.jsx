import { useState } from "react";
import { LogoutButton } from "@/features/auth/logout";
import "./UserAccountMenu.css";

const ABREVIATURAS_RANGO = {
  "General de Ejército": "Gral. Ejto.",
  "General de División": "Gral. Div.",
  "General de Brigada": "Gral. Brig.",
  "Teniente Coronel": "Tcnl.",
  "Suboficial Maestre": "Sof. Mtre.",
  "Suboficial Mayor": "Sof. My.",
  "Suboficial Primero": "Sof. 1ro.",
  "Suboficial Segundo": "Sof. 2do.",
  "Sargento Primero": "Sgto. 1ro.",
  "Sargento Segundo": "Sgto. 2do.",
  "Sargento Inicial": "Sgto. Ini.",
  "Suboficial Inicial": "Sof. Ini.",
  Coronel: "Cnl.",
  Mayor: "My.",
  Capitán: "Cap.",
  Teniente: "Tte.",
  Subteniente: "Subt.",
};

export function UserAccountMenu({ user }) {
  const [open, setOpen] = useState(false);
  if (!user) return null;

  const name = user.full_name || `${user.first_name ?? ""} ${user.last_name ?? ""}`.trim() || user.username;
  const rank = ABREVIATURAS_RANGO[user.rango] || user.rango || "Usuario";

  return (
    <div className="account-menu">
      <button
        className="account-menu__trigger"
        type="button"
        aria-expanded={open}
        aria-controls="account-menu-options"
        onClick={() => setOpen((current) => !current)}
      >
        <span className="account-menu__rank">{rank}</span>
        <span className="account-menu__name">{name}</span>
        <span className="account-menu__chevron" aria-hidden="true">⌄</span>
      </button>
      {open && <div className="account-menu__options" id="account-menu-options"><LogoutButton /></div>}
    </div>
  );
}

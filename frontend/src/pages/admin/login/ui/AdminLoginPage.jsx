import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { LoginForm } from "@/features/auth/login";
import { LogoutButton } from "@/features/auth/logout";
import { useSession } from "@/entities/session";
import { ADMIN_PANEL_ROLES, ROLE_LABELS } from "@/entities/user";
import logoImg from "@/shared/assets/logo.png";
import { LoadingState } from "@/shared/ui";
import "./AdminLoginPage.css";

export function AdminLoginPage() {
  const { user, isLoading } = useSession();
  const navigate = useNavigate();
  const location = useLocation();
  const from = location.state?.from?.pathname ?? "/";

  if (isLoading) return <LoadingState label="Verificando sesión…" />;
  if (user && ADMIN_PANEL_ROLES.includes(user.role)) return <Navigate to={from} replace />;

  return (
    <main className="admin-login">
      <div className="admin-login__card">
        <img className="admin-login__logo" src={logoImg} alt="Logo del sistema de libretas" />
        <h1>Panel de administración</h1>
        {user ? (
          <div className="ui-form">
            <p className="ui-form__alert" role="alert">
              Tu rol ({ROLE_LABELS[user.role] ?? user.role}) no tiene acceso al panel de administración.
            </p>
            <LogoutButton variant="secondary" />
          </div>
        ) : (
          <LoginForm onSuccess={(u) => ADMIN_PANEL_ROLES.includes(u.role) && navigate(from, { replace: true })} />
        )}
      </div>
    </main>
  );
}

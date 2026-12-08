import { Link } from "react-router-dom";
import { LogoutButton } from "@/features/auth/logout";
import { EmptyState } from "@/shared/ui";

export function UnauthorizedPage() {
  return (
    <main style={{ padding: "2rem" }}>
      <EmptyState
        title="No tienes acceso a esta sección"
        description="Tu rol no tiene permisos para ver esta página. Si crees que es un error, contacta a un administrador."
        action={
          <div style={{ display: "flex", gap: "0.5rem" }}>
            <Link className="ui-button ui-button--secondary" to="/">
              Ir al inicio
            </Link>
            <LogoutButton variant="secondary" />
          </div>
        }
      />
    </main>
  );
}

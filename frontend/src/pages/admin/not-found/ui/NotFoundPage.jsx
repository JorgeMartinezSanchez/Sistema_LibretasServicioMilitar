import { Link } from "react-router-dom";
import { EmptyState } from "@/shared/ui";

export function NotFoundPage() {
  return (
    <EmptyState
      title="Página no encontrada"
      description="La dirección no existe dentro del panel."
      action={
        <Link className="ui-button ui-button--secondary" to="/">
          Volver al inicio
        </Link>
      }
    />
  );
}

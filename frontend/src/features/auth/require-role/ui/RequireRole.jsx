import { Navigate, useLocation } from "react-router-dom";
import { useSession } from "@/entities/session";
import { ErrorState, LoadingState } from "@/shared/ui";

/**
 * Protege rutas por rol en el frontend (solo UX: el backend vuelve a validar
 * el rol en cada endpoint, que es la verificación que realmente cuenta).
 */
export function RequireRole({ roles, children, loginPath = "/login", unauthorizedPath = "/sin-acceso" }) {
  const { user, isLoading, error, refetch } = useSession();
  const location = useLocation();

  if (isLoading) return <LoadingState label="Verificando sesión…" />;
  if (error) return <ErrorState error={error} onRetry={refetch} />;
  if (!user) return <Navigate to={loginPath} replace state={{ from: location }} />;
  if (roles && !roles.includes(user.role)) return <Navigate to={unauthorizedPath} replace />;
  return children;
}

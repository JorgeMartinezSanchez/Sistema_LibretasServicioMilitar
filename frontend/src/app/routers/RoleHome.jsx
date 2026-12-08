import { Navigate } from "react-router-dom";
import { useSession } from "@/entities/session";
import { ROLES } from "@/entities/user";
import { ADMIN_ROUTES } from "@/shared/config";

/** Página inicial del panel según el rol: ADMIN -> usuarios, SUPERVISOR -> métricas. */
export function RoleHome() {
  const { user } = useSession();
  return <Navigate to={user?.role === ROLES.ADMIN ? ADMIN_ROUTES.USERS : ADMIN_ROUTES.METRICS} replace />;
}

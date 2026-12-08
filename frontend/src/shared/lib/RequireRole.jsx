import { Navigate } from "react-router-dom";
import { useAuth } from "@/app/providers/AuthProvider";

export function RequireRole({ roles, children }) {
  const { user, loading } = useAuth();
  if (loading) return <div role="status">Verificando sesión…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (!roles.includes(user.role)) return <Navigate to="/unauthorized" replace />;
  return children;
}
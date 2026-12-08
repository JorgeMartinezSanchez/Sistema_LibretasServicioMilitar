import { createBrowserRouter } from "react-router-dom";
import { AdminLoginPage } from "@/pages/admin/login";
import { UsersPage } from "@/pages/admin/users";
import { AuditPage } from "@/pages/admin/audit";
import { UnauthorizedPage } from "@/pages/admin/unauthorized";
import { NotFoundPage } from "@/pages/admin/not-found";
import { RequireRole } from "@/features/auth/require-role";
import { ROLES } from "@/entities/user";
import { AdminLayout } from "@/widgets/admin-layout";
import { ADMIN_ROUTES } from "@/shared/config";
import { RoleHome } from "./RoleHome";

const { ADMIN, SUPERVISOR } = ROLES;

export const adminRouter = createBrowserRouter([
  { path: ADMIN_ROUTES.LOGIN, element: <AdminLoginPage /> },
  { path: ADMIN_ROUTES.UNAUTHORIZED, element: <UnauthorizedPage /> },
  {
    path: "/",
    element: (
      <RequireRole roles={[ADMIN, SUPERVISOR]}>
        <AdminLayout />
      </RequireRole>
    ),
    children: [
      { index: true, element: <RoleHome /> },
      {
        path: ADMIN_ROUTES.USERS,
        element: (
          <RequireRole roles={[ADMIN]}>
            <UsersPage />
          </RequireRole>
        ),
      },
      {
        path: ADMIN_ROUTES.METRICS,
        // Carga diferida: Recharts solo se descarga al abrir Métricas.
        lazy: async () => ({ Component: (await import("@/pages/admin/metrics")).MetricsPage }),
      },
      { path: ADMIN_ROUTES.AUDIT, element: <AuditPage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);

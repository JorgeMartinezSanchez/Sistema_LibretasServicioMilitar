import { createBrowserRouter, Navigate } from "react-router-dom";
import { LoginPage } from "@/pages/login";
import { UsersPage } from "@/pages/admin/users";
import { MetricsPage } from "@/pages/admin/metrics";
import { AuditPage } from "@/pages/admin/audit";
import { RequireRole } from "@/shared/lib/RequireRole";
import { AdminLayout } from "./AdminLayout"; // menú lateral + <Outlet />

export const adminRouter = createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  {
    path: "/",
    element: <RequireRole roles={["ADMIN"]}><AdminLayout /></RequireRole>,
    children: [
      { index: true, element: <Navigate to="/usuarios" replace /> },
      { path: "usuarios", element: <UsersPage /> },
      { path: "metricas", element: <MetricsPage /> },
      { path: "auditoria", element: <AuditPage /> },
    ],
  },
]);
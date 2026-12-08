// app/providers/RouterProvider.jsx
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ROUTES } from "@/shared/config/routes";
import { LoginPage } from "@/pages/login";

export function RouterProvider() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path={ROUTES.HOME} element={<HomePage />} />
        <Route path={ROUTES.LOGIN} element={<LoginPage />} />
      </Routes>
    </BrowserRouter>
  );
}
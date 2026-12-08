export const APP = import.meta.env.VITE_APP ?? "main";
export const IS_ADMIN = APP === "admin";
export const DJANGO_URL = import.meta.env.VITE_DJANGO_URL;
export const FLASK_URL = import.meta.env.VITE_FLASK_URL;

// URL del panel de administración (otra app / subdominio). Los ADMIN y
// SUPERVISOR que inician sesión en la app principal se redirigen aquí.
export const ADMIN_URL = import.meta.env.VITE_ADMIN_URL ?? "http://localhost:5174";

// URL base de la API. Sin VITE_DJANGO_URL se usan rutas relativas (/api/...),
// que el proxy de Vite (vite.config.js) o nginx redirigen al backend.
export const API_URL = DJANGO_URL ?? "";

// Modo mock: un "backend falso" en memoria (shared/api/mock) para trabajar
// en el frontend sin Django. Se activa con VITE_USE_MOCKS=true o, por defecto,
// cuando no hay VITE_DJANGO_URL. VITE_USE_MOCKS=false lo apaga siempre.
const mocksFlag = import.meta.env.VITE_USE_MOCKS;
export const USE_MOCKS =
  mocksFlag === "true" || (mocksFlag !== "false" && !DJANGO_URL);

// Probabilidad (0..1) de que el mock responda 500, para probar estados de error.
export const MOCK_ERROR_RATE = Number(import.meta.env.VITE_MOCK_ERROR_RATE ?? 0);

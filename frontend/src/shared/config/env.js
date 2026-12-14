export const APP = import.meta.env.VITE_APP ?? "main";
export const IS_ADMIN = APP === "admin";
export const DJANGO_URL = import.meta.env.VITE_DJANGO_URL;
export const FLASK_URL = import.meta.env.VITE_FLASK_URL;

// URL del panel de administración (otra app / subdominio). Los ADMIN y
// SUPERVISOR que inician sesión en la app principal se redirigen aquí.
export const ADMIN_URL = import.meta.env.VITE_ADMIN_URL ?? "http://localhost:5174";

// ¿De dónde salen los datos? (ver las variables VITE_* del .env raíz)
//  - VITE_USE_MOCKS=true                -> backend falso en memoria (shared/api/mock)
//  - VITE_USE_MOCKS=false sin URL       -> Django real por el proxy de Vite (/api -> localhost:8000)
//  - VITE_DJANGO_URL=https://...        -> Django real en esa URL (producción / Docker)
//  - nada definido                      -> mock (para poder trabajar sin backend)
const mocksFlag = import.meta.env.VITE_USE_MOCKS;
export const USE_MOCKS = mocksFlag === "true" || (mocksFlag !== "false" && !DJANGO_URL);

// Base de las rutas de Django. Vacía = mismo origen (proxy de Vite o nginx).
// Las rutas ya incluyen el prefijo: /api/users/, /api/auth/me/...
export const API_URL = (DJANGO_URL ?? "").replace(/\/$/, "");

// Base de Flask. En desarrollo, /flask lo redirige el proxy de Vite a localhost:5000.
export const FLASK_API_URL = (FLASK_URL ?? "/flask").replace(/\/$/, "");

// Probabilidad (0..1) de que el mock responda 500, para probar estados de error.
export const MOCK_ERROR_RATE = Number(import.meta.env.VITE_MOCK_ERROR_RATE ?? 0);

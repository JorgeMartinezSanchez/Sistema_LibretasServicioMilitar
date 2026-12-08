import { http } from "@/shared/api";
import { API_URL } from "@/shared/config";

/** POST /api/auth/login/ { email, password } -> { user }. El backend responde con la cookie del JWT. */
export const login = (credentials) => http.post("/api/auth/login/", credentials);

/** POST /api/auth/logout/ -> borra la cookie en el backend. */
export const logout = () => http.post("/api/auth/logout/");

/** GET /api/auth/me/ -> usuario autenticado (401 si no hay sesión). */
export const getMe = ({ signal } = {}) => http.get("/api/auth/me/", { signal });

/**
 * Login con GitHub / Google: el navegador va al backend, que hace el flujo
 * OAuth y vuelve a `next` con la cookie ya puesta.
 */
export const getOAuthUrl = (provider, next = window.location.origin) =>
  `${API_URL}/api/auth/${provider}/login/?next=${encodeURIComponent(next)}`;

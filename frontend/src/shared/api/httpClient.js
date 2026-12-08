import { API_URL, FLASK_API_URL, USE_MOCKS } from "@/shared/config";
import { ApiError, toApiError } from "./ApiError";

const REQUEST_TIMEOUT_MS = 15_000;
const SAFE_METHODS = ["GET", "HEAD", "OPTIONS"];

function getCookie(name) {
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : null;
}

/** Quita parámetros vacíos para no mandar ?role=&search= al backend. */
function cleanParams(params = {}) {
  return Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== ""),
  );
}

function buildUrl(baseUrl, path, params) {
  const query = new URLSearchParams(cleanParams(params)).toString();
  return `${baseUrl}${path}${query ? `?${query}` : ""}`;
}

/**
 * Une la señal de TanStack Query (cancelar al cambiar de filtro / desmontar)
 * con un timeout, para que una petición colgada no deje la vista cargando para siempre.
 */
function withTimeout(signal, ms) {
  const timeout = AbortSignal.timeout(ms);
  return signal ? AbortSignal.any([signal, timeout]) : timeout;
}

async function parseBody(response) {
  if (response.status === 204) return null;
  const text = await response.text();
  if (!text) return null;
  const isJson = response.headers.get("content-type")?.includes("application/json");
  if (!isJson) {
    // p. ej. la página HTML de error de Django: no se muestra al usuario.
    return response.ok ? text : null;
  }
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

/**
 * Django solo entrega la cookie `csrftoken` si alguna vista la pide.
 * Antes del primer POST/PATCH/DELETE, si no existe, se pide a
 * GET /api/auth/csrf/ (vista con @ensure_csrf_cookie).
 */
const csrfRequests = new Map();
async function ensureCsrfToken(baseUrl) {
  const existing = getCookie("csrftoken");
  if (existing) return existing;
  if (!csrfRequests.has(baseUrl)) {
    csrfRequests.set(
      baseUrl,
      fetch(`${baseUrl}/api/auth/csrf/`, { credentials: "include" })
        .catch(() => null)
        .finally(() => csrfRequests.delete(baseUrl)),
    );
  }
  await csrfRequests.get(baseUrl);
  return getCookie("csrftoken");
}

async function realRequest(method, path, { params, body, signal, baseUrl, csrf = true, timeout = REQUEST_TIMEOUT_MS }) {
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (csrf && !SAFE_METHODS.includes(method)) {
    const token = await ensureCsrfToken(baseUrl);
    if (token) headers["X-CSRFToken"] = token;
  }

  let response;
  try {
    response = await fetch(buildUrl(baseUrl, path, params), {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      credentials: "include", // envía la cookie con el JWT (compartida entre subdominios)
      signal: withTimeout(signal, timeout),
    });
  } catch (error) {
    // Cancelación pedida por TanStack Query: se propaga tal cual (no es un error).
    if (signal?.aborted) throw error;
    if (error.name === "TimeoutError")
      throw new ApiError("El servidor tardó demasiado en responder. Inténtalo de nuevo.", { status: 0 });
    throw new ApiError("No se pudo conectar con el servidor. Revisa tu conexión.", { status: 0 });
  }

  const data = await parseBody(response);
  if (!response.ok) throw toApiError(response.status, data);
  return data;
}

async function mockRequest(method, path, options) {
  // Import dinámico: el backend falso solo se descarga si USE_MOCKS está activo,
  // así no engorda el build de producción.
  const { handleMockRequest } = await import("./mock/server");
  return handleMockRequest(method, path, options);
}

/**
 * Crea un cliente HTTP para un backend.
 * - baseUrl: origen del backend ("" = mismo origen, vía proxy de Vite / nginx)
 * - mock: si es true, responde el backend falso en memoria (shared/api/mock)
 * - csrf: si se envía X-CSRFToken (Django sí; Flask no lo usa)
 */
export function createHttpClient({ baseUrl = "", mock = false, csrf = true } = {}) {
  const request = (method, path, options = {}) =>
    mock ? mockRequest(method, path, options) : realRequest(method, path, { csrf, ...options, baseUrl });

  return {
    get: (path, options) => request("GET", path, options),
    post: (path, body, options) => request("POST", path, { ...options, body }),
    put: (path, body, options) => request("PUT", path, { ...options, body }),
    patch: (path, body, options) => request("PATCH", path, { ...options, body }),
    delete: (path, options) => request("DELETE", path, options),
  };
}

/** API de Django (backend.dominio.com). Es la que usan las entidades. */
export const djangoApi = createHttpClient({ baseUrl: API_URL, mock: USE_MOCKS });

/** Servicios de Flask (servicios.dominio.com). Sin mock: si no responde, la vista muestra el error. */
export const flaskApi = createHttpClient({ baseUrl: FLASK_API_URL, csrf: false });

/** Alias histórico: las entidades importan `http`. */
export const http = djangoApi;

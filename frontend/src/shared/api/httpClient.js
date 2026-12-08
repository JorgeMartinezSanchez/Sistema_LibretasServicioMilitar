import { API_URL, USE_MOCKS } from "@/shared/config";
import { ApiError, toApiError } from "./ApiError";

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

async function realRequest(method, path, { params, body, signal, baseUrl = API_URL }) {
  const query = new URLSearchParams(cleanParams(params)).toString();
  const url = `${baseUrl}${path}${query ? `?${query}` : ""}`;

  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  // Django exige el token CSRF en métodos que modifican datos
  // cuando la autenticación va por cookie.
  if (method !== "GET") {
    const csrf = getCookie("csrftoken");
    if (csrf) headers["X-CSRFToken"] = csrf;
  }

  let response;
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      credentials: "include", // envía la cookie con el JWT (compartida entre subdominios)
      signal,
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new ApiError("No se pudo conectar con el servidor. Revisa tu conexión.", { status: 0 });
  }

  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!response.ok) throw toApiError(response.status, data);
  return data;
}

async function mockRequest(method, path, options) {
  // Import dinámico: el backend falso solo se descarga si USE_MOCKS está activo,
  // así no engorda el build de producción.
  const { handleMockRequest } = await import("./mock/server");
  return handleMockRequest(method, path, options);
}

function request(method, path, options = {}) {
  return USE_MOCKS ? mockRequest(method, path, options) : realRequest(method, path, options);
}

export const http = {
  get: (path, options) => request("GET", path, options),
  post: (path, body, options) => request("POST", path, { ...options, body }),
  patch: (path, body, options) => request("PATCH", path, { ...options, body }),
  put: (path, body, options) => request("PUT", path, { ...options, body }),
  delete: (path, options) => request("DELETE", path, options),
};

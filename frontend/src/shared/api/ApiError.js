/**
 * Error normalizado de la API.
 * - status: código HTTP (0 = sin conexión / red caída)
 * - fieldErrors: errores por campo devueltos por el backend
 *   (formato DRF: { campo: ["mensaje"] }) para mostrarlos en los formularios.
 */
export class ApiError extends Error {
  constructor(message, { status = 0, fieldErrors = null, data = null } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
    this.data = data;
  }

  get isUnauthorized() {
    return this.status === 401;
  }

  get isForbidden() {
    return this.status === 403;
  }
}

const GENERIC_MESSAGES = {
  0: "No se pudo conectar con el servidor. Revisa tu conexión.",
  400: "Hay datos inválidos en la solicitud.",
  401: "Tu sesión expiró. Vuelve a iniciar sesión.",
  403: "No tienes permisos para realizar esta acción.",
  404: "El recurso solicitado no existe.",
  500: "Ocurrió un error en el servidor. Inténtalo de nuevo.",
};

/** Convierte el cuerpo de una respuesta de error (DRF/Flask) en un ApiError. */
export function toApiError(status, data) {
  let message = GENERIC_MESSAGES[status] ?? GENERIC_MESSAGES[500];
  let fieldErrors = null;

  if (data && typeof data === "object") {
    if (typeof data.detail === "string") message = data.detail;
    else if (Array.isArray(data.detail)) message = data.detail.join(" ");
    else if (typeof data.message === "string") message = data.message;
    else if (typeof data.mensaje === "string") message = data.mensaje;

    const fields = Object.entries(data).filter(
      ([key]) => !["detail", "message", "non_field_errors"].includes(key),
    );
    if (fields.length) {
      fieldErrors = Object.fromEntries(
        fields.map(([key, value]) => [key, Array.isArray(value) ? value.join(" ") : String(value)]),
      );
    }
    if (Array.isArray(data.non_field_errors)) message = data.non_field_errors.join(" ");
  }

  return new ApiError(message, { status, fieldErrors, data });
}

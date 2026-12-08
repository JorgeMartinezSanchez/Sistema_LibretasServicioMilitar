export const AUDIT_ACTION_LABELS = {
  LOGIN: "Inicio de sesión",
  LOGOUT: "Cierre de sesión",
  CREATE: "Creación",
  UPDATE: "Modificación",
  DELETE: "Eliminación",
  STATE_CHANGE: "Cambio de estado",
  ROLE_CHANGE: "Cambio de rol",
};

export const AUDIT_ACTION_TONES = {
  LOGIN: "green",
  LOGOUT: "neutral",
  CREATE: "blue",
  UPDATE: "amber",
  DELETE: "red",
  STATE_CHANGE: "olive",
  ROLE_CHANGE: "purple",
};

export const AUDIT_ACTION_OPTIONS = Object.entries(AUDIT_ACTION_LABELS).map(([value, label]) => ({ value, label }));

export const AUDIT_ENTITY_OPTIONS = ["Libreta", "Usuario", "Premilitar", "Militar", "Sesion"].map((value) => ({
  value,
  label: value === "Sesion" ? "Sesión" : value,
}));

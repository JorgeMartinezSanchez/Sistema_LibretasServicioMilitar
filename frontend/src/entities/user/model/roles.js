export const ROLES = {
  ADMIN: "ADMIN",
  SUPERVISOR: "SUPERVISOR",
  REGISTRADOR: "REGISTRADOR",
  RECEPCIONISTA: "RECEPCIONISTA",
  ENTREGADOR: "ENTREGADOR",
};

export const ROLE_LABELS = {
  ADMIN: "Administrador",
  SUPERVISOR: "Supervisor",
  REGISTRADOR: "Registrador",
  RECEPCIONISTA: "Recepcionista",
  ENTREGADOR: "Entregador",
};

export const ROLE_TONES = {
  ADMIN: "red",
  SUPERVISOR: "purple",
  REGISTRADOR: "blue",
  RECEPCIONISTA: "amber",
  ENTREGADOR: "olive",
};

export const ROLE_OPTIONS = Object.values(ROLES).map((value) => ({ value, label: ROLE_LABELS[value] }));

/** Roles que pueden entrar al panel de administración. */
export const ADMIN_PANEL_ROLES = [ROLES.ADMIN, ROLES.SUPERVISOR];

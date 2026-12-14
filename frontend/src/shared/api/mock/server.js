/**
 * Backend falso que imita el contrato de la API de Django
 * (documentado en frontend/docs/admin-panel.md).
 * Simula latencia, paginación/filtros/orden en "servidor", permisos por rol,
 * errores de validación y, opcionalmente, fallos aleatorios.
 */
import { MOCK_ERROR_RATE } from "@/shared/config";
import { ApiError, toApiError } from "../ApiError";
import { AUDIT_ACTIONS, LIBRETA_STATES, getDb, normalizeText } from "./db";

// La sesión del mock vive en una cookie (como el JWT real). Las cookies no
// distinguen puertos, así que localhost:5173 (app) y localhost:5174 (panel)
// comparten la sesión, igual que dominio.com y admin.dominio.com en producción.
const SESSION_COOKIE = "mock_session_user_id";

const readSession = () => document.cookie.match(new RegExp(`(?:^|; )${SESSION_COOKIE}=(\\d+)`))?.[1] ?? null;
const writeSession = (id) => {
  document.cookie = `${SESSION_COOKIE}=${id}; path=/; SameSite=Lax`;
};
const clearSession = () => {
  document.cookie = `${SESSION_COOKIE}=; path=/; max-age=0; SameSite=Lax`;
};
// Login por correo (en Django: USERNAME_FIELD = "email" en el User propio)
const DEMO_PASSWORDS = {
  "admin@servicio-militar.bo": "admin123",
  "supervisor@servicio-militar.bo": "super123",
  "registrador@servicio-militar.bo": "regis123",
};
const ROLES = ["ADMIN", "SUPERVISOR", "REGISTRADOR", "RECEPCIONISTA", "ENTREGADOR"];

function delay(signal) {
  const ms = 250 + Math.random() * 450;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(resolve, ms);
    signal?.addEventListener("abort", () => {
      clearTimeout(timer);
      reject(new DOMException("Aborted", "AbortError"));
    });
  });
}

const fail = (status, data) => {
  throw toApiError(status, data);
};

function currentUser() {
  const id = Number(readSession());
  return getDb().users.find((u) => u.id === id && u.is_active) ?? null;
}

function requireRole(...roles) {
  const user = currentUser();
  if (!user) fail(401, { detail: "No autenticado." });
  if (roles.length && !roles.includes(user.role)) fail(403, { detail: "No tienes permisos para realizar esta acción." });
  return user;
}

function addAudit(actor, action, entity, entityId, detail) {
  const { audit } = getDb();
  audit.unshift({
    id: (audit[0]?.id ?? 0) + 1,
    timestamp: new Date().toISOString(),
    actor: actor.username,
    actor_id: actor.id,
    action,
    entity,
    entity_id: entityId,
    detail,
    ip: "127.0.0.1",
  });
}

function paginate(rows, params) {
  const page = Math.max(1, Number(params.page) || 1);
  const pageSize = Math.min(100, Math.max(1, Number(params.page_size) || 25));
  const start = (page - 1) * pageSize;
  if (start > 0 && start >= rows.length) fail(404, { detail: "Página inválida." });
  return {
    count: rows.length,
    next: start + pageSize < rows.length ? page + 1 : null,
    previous: page > 1 ? page - 1 : null,
    results: rows.slice(start, start + pageSize),
  };
}

function sortRows(rows, ordering, allowed, fallback) {
  const key = ordering && allowed.includes(ordering.replace(/^-/, "")) ? ordering : fallback;
  const desc = key.startsWith("-");
  const field = key.replace(/^-/, "");
  return [...rows].sort((a, b) => {
    const va = a[field] ?? "";
    const vb = b[field] ?? "";
    const cmp = typeof va === "number" && typeof vb === "number" ? va - vb : String(va).localeCompare(String(vb), "es");
    return desc ? -cmp : cmp;
  });
}

function validateUser(body, { partial = false, excludeId = null } = {}) {
  const errors = {};
  const { users } = getDb();
  if (!partial || "username" in body) {
    if (!body.username || !/^[\w.@+-]{3,150}$/.test(body.username)) errors.username = ["Nombre de usuario inválido."];
    else if (users.some((u) => u.username === body.username && u.id !== excludeId))
      errors.username = ["Ya existe un usuario con ese nombre."];
  }
  if (!partial || "email" in body) {
    if (!body.email || !/^\S+@\S+\.\S+$/.test(body.email)) errors.email = ["Correo inválido."];
    else if (users.some((u) => u.email === body.email && u.id !== excludeId))
      errors.email = ["Ya existe un usuario con ese correo."];
  }
  if ((!partial || "role" in body) && !ROLES.includes(body.role)) errors.role = ["Rol inválido."];
  if (body.password !== undefined && String(body.password).length < 8)
    errors.password = ["La contraseña debe tener al menos 8 caracteres."];
  if (Object.keys(errors).length) fail(400, errors);
}

const routes = [
  {
    method: "POST",
    path: /^\/api\/auth\/login\/$/,
    handler: ({ body }) => {
      const email = String(body?.email ?? "").trim().toLowerCase();
      const user = getDb().users.find((u) => u.email.toLowerCase() === email);
      if (!user || DEMO_PASSWORDS[user.email] !== body?.password)
        fail(400, { non_field_errors: ["Correo o contraseña incorrectos."] });
      if (!user.is_active) fail(403, { detail: "La cuenta está desactivada." });
      writeSession(user.id);
      user.last_login = new Date().toISOString();
      addAudit(user, "LOGIN", "Sesion", null, "Correo/contraseña");
      return { user };
    },
  },
  {
    method: "POST",
    path: /^\/api\/auth\/logout\/$/,
    handler: () => {
      const user = currentUser();
      if (user) addAudit(user, "LOGOUT", "Sesion", null, "");
      clearSession();
      return null;
    },
  },
  {
    method: "GET",
    path: /^\/api\/auth\/me\/$/,
    handler: () => requireRole(),
  },
  {
    method: "GET",
    path: /^\/api\/users\/$/,
    handler: ({ params }) => {
      requireRole("ADMIN");
      let rows = getDb().users;
      if (params.search) {
        const q = normalizeText(params.search);
        rows = rows.filter((u) => normalizeText(`${u.username} ${u.full_name} ${u.email}`).includes(q));
      }
      if (params.role) rows = rows.filter((u) => u.role === params.role);
      if (params.is_active === "true" || params.is_active === "false")
        rows = rows.filter((u) => String(u.is_active) === params.is_active);
      rows = sortRows(rows, params.ordering, ["username", "full_name", "email", "role", "date_joined", "last_login"], "-date_joined");
      return paginate(rows, params);
    },
  },
  {
    method: "GET",
    path: /^\/api\/rangos\/$/,
    handler: () => { requireRole("ADMIN"); return getDb().ranks; },
  },
  {
    method: "GET",
    path: /^\/api\/militares\/$/,
    handler: ({ params }) => {
      requireRole("ADMIN");
      const q = normalizeText(params.q ?? "");
      return getDb().militaries.filter((m) => normalizeText(`${m.nombre_completo} ${m.rango}`).includes(q)).slice(0, 100);
    },
  },
  {
    method: "POST",
    path: /^\/api\/militares\/$/,
    handler: ({ body }) => {
      requireRole("ADMIN");
      const { militaries, ranks } = getDb();
      const rank = ranks.find((item) => item.id === Number(body.rango_id));
      if (!rank) fail(400, { rango_id: ["Selecciona un rango válido."] });
      const item = { id: militaries.length + 1, rango: rank.nombre, persona: {
        primer_nombre: body.primer_nombre, segundo_nombre: body.segundo_nombre || "",
        apellido_paterno: body.apellido_paterno, apellido_materno: body.apellido_materno,
      } };
      item.nombre_completo = `${body.primer_nombre} ${body.segundo_nombre || ""} ${body.apellido_paterno} ${body.apellido_materno}`.replace(/\s+/g, " ").trim();
      militaries.push(item);
      return item;
    },
  },
  {
    method: "POST",
    path: /^\/api\/users\/$/,
    handler: ({ body }) => {
      const actor = requireRole("ADMIN");
      const payload = { ...body, username: body.username || String(body.email ?? "").split("@", 1)[0] };
      validateUser(payload);
      const { users } = getDb();
      if (payload.role === "ADMIN" && users.some((u) => u.role === "ADMIN")) fail(400, { role: ["Ya existe un administrador."] });
      const persona = getDb().militaries.find((m) => m.id === Number(body.militar))?.persona;
      const username = payload.username;
      const user = {
        id: Math.max(...users.map((u) => u.id)) + 1,
        username,
        first_name: persona ? `${persona.primer_nombre} ${persona.segundo_nombre}`.trim() : body.first_name ?? "",
        last_name: persona ? `${persona.apellido_paterno} ${persona.apellido_materno}`.trim() : body.last_name ?? "",
        full_name: persona ? `${persona.primer_nombre} ${persona.segundo_nombre} ${persona.apellido_paterno} ${persona.apellido_materno}`.trim() : `${body.first_name ?? ""} ${body.last_name ?? ""}`.trim(),
        email: payload.email,
        role: payload.role,
        is_active: body.is_active ?? true,
        date_joined: new Date().toISOString(),
        last_login: null,
      };
      users.unshift(user);
      if (payload.password) DEMO_PASSWORDS[user.email] = payload.password; // así puede iniciar sesión en el mock
      addAudit(actor, "CREATE", "Usuario", user.id, `Usuario ${user.username} creado con rol ${user.role}`);
      return user;
    },
  },
  {
    method: "PATCH",
    path: /^\/api\/users\/(\d+)\/$/,
    handler: ({ body, match }) => {
      const actor = requireRole("ADMIN");
      const user = getDb().users.find((u) => u.id === Number(match[1]));
      if (!user) fail(404, { detail: "Usuario no encontrado." });
      if (body.role === "ADMIN" && user.role !== "ADMIN")
        fail(400, { role: ["Ya existe un administrador; no puedes asignar ese rol a otra cuenta."] });
      if (user.id === actor.id && (body.role && body.role !== "ADMIN" || body.is_active === false))
        fail(400, { detail: "No puedes quitarte el rol de administrador ni desactivar tu propia cuenta." });
      validateUser(body, { partial: true, excludeId: user.id });
      if (body.role && body.role !== user.role)
        addAudit(actor, "ROLE_CHANGE", "Usuario", user.id, `${user.username}: ${user.role} → ${body.role}`);
      if ("is_active" in body && body.is_active !== user.is_active)
        addAudit(actor, "UPDATE", "Usuario", user.id, `${user.username}: ${body.is_active ? "activado" : "desactivado"}`);
      Object.assign(user, body);
      user.full_name = `${user.first_name} ${user.last_name}`.trim();
      return user;
    },
  },
  {
    method: "GET",
    path: /^\/api\/metrics\/summary\/$/,
    handler: ({ params }) => {
      requireRole("ADMIN", "SUPERVISOR");
      const days = [7, 30, 90].includes(Number(params.days)) ? Number(params.days) : 30;
      const { users, audit, libretas } = getDb();
      const since = Date.now() - days * 24 * 60 * 60 * 1000;
      const daily = new Map();
      for (let i = days - 1; i >= 0; i--) {
        const d = new Date(Date.now() - i * 24 * 60 * 60 * 1000).toISOString().slice(0, 10);
        daily.set(d, 0);
      }
      for (const e of audit) {
        if (Date.parse(e.timestamp) < since) continue;
        const d = e.timestamp.slice(0, 10);
        if (daily.has(d)) daily.set(d, daily.get(d) + 1);
      }
      return {
        generated_at: new Date().toISOString(),
        days,
        total_usuarios: users.length,
        usuarios_activos: users.filter((u) => u.is_active).length,
        total_libretas: Object.values(libretas).reduce((a, b) => a + b, 0),
        eventos_periodo: [...daily.values()].reduce((a, b) => a + b, 0),
        libretas_por_estado: LIBRETA_STATES.map((s) => ({ ...s, total: libretas[s.estado] })),
        usuarios_por_rol: ROLES.map((role) => ({ role, total: users.filter((u) => u.role === role).length })),
        actividad_diaria: [...daily].map(([fecha, total]) => ({ fecha, total })),
      };
    },
  },
  {
    method: "GET",
    path: /^\/api\/audit\/$/,
    handler: ({ params }) => {
      requireRole("ADMIN", "SUPERVISOR");
      let rows = getDb().audit;
      if (params.search) {
        const q = normalizeText(params.search);
        rows = rows.filter((e) => normalizeText(`${e.actor} ${e.detail} ${e.entity} ${e.entity_id ?? ""} ${e.ip}`).includes(q));
      }
      if (params.action && AUDIT_ACTIONS.includes(params.action)) rows = rows.filter((e) => e.action === params.action);
      if (params.entity) rows = rows.filter((e) => e.entity === params.entity);
      if (params.date_from) rows = rows.filter((e) => e.timestamp.slice(0, 10) >= params.date_from);
      if (params.date_to) rows = rows.filter((e) => e.timestamp.slice(0, 10) <= params.date_to);
      rows = sortRows(rows, params.ordering, ["timestamp", "actor", "action", "entity"], "-timestamp");
      return paginate(rows, params);
    },
  },
];

export async function handleMockRequest(method, path, { params = {}, body, signal } = {}) {
  await delay(signal);
  const route = routes.find((r) => r.method === method && r.path.test(path));
  if (!route) throw new ApiError(`Mock: ruta no implementada ${method} ${path}`, { status: 404 });
  const isAuthRoute = path.startsWith("/api/auth/");
  if (!isAuthRoute && Math.random() < MOCK_ERROR_RATE) fail(500, { detail: "Error simulado del servidor (mock)." });
  const result = route.handler({ params, body, match: path.match(route.path) });
  // Copia profunda: la UI nunca debe mutar la "base de datos".
  return result == null ? result : structuredClone(result);
}

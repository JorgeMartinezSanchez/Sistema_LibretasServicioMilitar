/**
 * "Base de datos" en memoria del backend falso.
 * Datos generados con una semilla fija: siempre son los mismos en cada recarga.
 * Solo se usa en modo mock (ver shared/config/env.js).
 */

const ROLES = ["ADMIN", "SUPERVISOR", "REGISTRADOR", "RECEPCIONISTA", "ENTREGADOR"];
const ROLE_WEIGHTS = [0.02, 0.08, 0.35, 0.3, 0.25];

const FIRST_NAMES = ["Juan", "María", "Carlos", "Ana", "Luis", "Sofía", "Jorge", "Lucía", "Pedro", "Valeria", "Diego", "Camila", "Miguel", "Daniela", "José", "Gabriela", "Fernando", "Paola", "Ricardo", "Andrea"];
const LAST_NAMES = ["Mamani", "Quispe", "Flores", "Rojas", "Vargas", "Gutiérrez", "Choque", "López", "Torrez", "Mendoza", "Fernández", "Martínez", "Sánchez", "Pérez", "Condori", "Romero", "Guzmán", "Rodríguez", "Castro", "Aguilar"];

export const AUDIT_ACTIONS = ["LOGIN", "LOGOUT", "CREATE", "UPDATE", "DELETE", "STATE_CHANGE", "ROLE_CHANGE"];
export const AUDIT_ENTITIES = ["Libreta", "Usuario", "Premilitar", "Militar", "Sesion"];

export const LIBRETA_STATES = [
  { estado: "REG", label: "Registrado" },
  { estado: "ENV", label: "Enviado" },
  { estado: "REC", label: "Recibido" },
  { estado: "DEV", label: "Devuelto para corrección" },
  { estado: "ENT", label: "Entregado" },
  { estado: "REV", label: "Revertido" },
  { estado: "SOL", label: "Solicitud de desarchivo" },
  { estado: "CON", label: "Concluido" },
];

// Generador pseudoaleatorio con semilla (mulberry32)
function createRandom(seed) {
  let a = seed;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const pick = (rand, list) => list[Math.floor(rand() * list.length)];

function pickWeighted(rand, list, weights) {
  let r = rand();
  for (let i = 0; i < list.length; i++) {
    r -= weights[i];
    if (r <= 0) return list[i];
  }
  return list[list.length - 1];
}

const strip = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const DAY = 24 * 60 * 60 * 1000;

function buildUsers(rand, total) {
  const now = Date.now();
  const demo = [
    { username: "admin", first_name: "Admin", last_name: "Sistema", role: "ADMIN" },
    { username: "supervisor", first_name: "Sara", last_name: "Supervisora", role: "SUPERVISOR" },
    { username: "registrador", first_name: "Raúl", last_name: "Registrador", role: "REGISTRADOR" },
  ];
  const users = [];
  const usernames = new Set();

  for (let i = 0; i < total; i++) {
    const base = demo[i] ?? {
      first_name: pick(rand, FIRST_NAMES),
      last_name: `${pick(rand, LAST_NAMES)} ${pick(rand, LAST_NAMES)}`,
      role: pickWeighted(rand, ROLES, ROLE_WEIGHTS),
    };
    let username = base.username;
    if (!username) {
      const root = strip(`${base.first_name[0]}${base.last_name.split(" ")[0]}`);
      username = root;
      let n = 1;
      while (usernames.has(username)) username = `${root}${++n}`;
    }
    usernames.add(username);

    const joined = now - Math.floor(rand() * 720) * DAY;
    users.push({
      id: i + 1,
      username,
      first_name: base.first_name,
      last_name: base.last_name,
      full_name: `${base.first_name} ${base.last_name}`,
      email: `${username}@servicio-militar.bo`,
      role: base.role,
      is_active: i < demo.length ? true : rand() > 0.12,
      date_joined: new Date(joined).toISOString(),
      last_login: rand() > 0.1 ? new Date(joined + rand() * (now - joined)).toISOString() : null,
    });
  }
  return users;
}

function buildAudit(rand, users, total) {
  const now = Date.now();
  const entries = [];
  for (let i = 0; i < total; i++) {
    const actor = users[Math.floor(rand() * Math.min(users.length, 400))];
    const action = pickWeighted(rand, AUDIT_ACTIONS, [0.25, 0.1, 0.2, 0.2, 0.03, 0.2, 0.02]);
    const entity =
      action === "LOGIN" || action === "LOGOUT"
        ? "Sesion"
        : action === "ROLE_CHANGE"
          ? "Usuario"
          : action === "STATE_CHANGE"
            ? "Libreta"
            : pick(rand, AUDIT_ENTITIES.slice(0, 4));
    const entityId = entity === "Sesion" ? null : 1 + Math.floor(rand() * 100000);
    let detail = "";
    if (action === "STATE_CHANGE") {
      const from = pick(rand, LIBRETA_STATES);
      const to = pick(rand, LIBRETA_STATES);
      detail = `${from.label} → ${to.label}`;
    } else if (action === "ROLE_CHANGE") {
      detail = `Rol cambiado a ${pick(rand, ROLES)}`;
    } else if (action === "LOGIN") {
      detail = pick(rand, ["Correo/contraseña", "GitHub", "Google"]);
    }
    entries.push({
      id: total - i,
      timestamp: new Date(now - Math.floor(rand() * 90 * DAY)).toISOString(),
      actor: actor.username,
      actor_id: actor.id,
      action,
      entity,
      entity_id: entityId,
      detail,
      ip: `10.${Math.floor(rand() * 255)}.${Math.floor(rand() * 255)}.${Math.floor(rand() * 255)}`,
    });
  }
  return entries.sort((a, b) => b.timestamp.localeCompare(a.timestamp)).map((e, i, all) => ({ ...e, id: all.length - i }));
}

function buildLibretaCounts(rand) {
  return Object.fromEntries(LIBRETA_STATES.map((s) => [s.estado, 2000 + Math.floor(rand() * 20000)]));
}

let db = null;

export function getDb() {
  if (!db) {
    const rand = createRandom(20261208);
    const users = buildUsers(rand, 5000);
    db = {
      users,
      ranks: ["Coronel", "Teniente Coronel", "Mayor", "Capitán", "Teniente", "Subteniente", "Suboficial Mayor", "Suboficial Primero", "Suboficial Segundo", "Sargento Primero", "Sargento Segundo"].map((nombre, i) => ({ id: i + 1, nombre })),
      militaries: [
        { id: 1, rango: "Coronel", nombre_completo: "Jorge Martinez Padilla", persona: { primer_nombre: "Jorge", segundo_nombre: "", apellido_paterno: "Martinez", apellido_materno: "Padilla" } },
        { id: 2, rango: "Mayor", nombre_completo: "Ismael Nicolás Copa Colque", persona: { primer_nombre: "Ismael", segundo_nombre: "Nicolás", apellido_paterno: "Copa", apellido_materno: "Colque" } },
      ],
      audit: buildAudit(rand, users, 20000),
      libretas: buildLibretaCounts(rand),
    };
  }
  return db;
}

export { strip as normalizeText };

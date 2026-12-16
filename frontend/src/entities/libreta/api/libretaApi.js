import { flaskApi } from "@/shared/api";

export const libretaKeys = {
  all: ["flask", "libretas"],
  list: (role, page, pageSize, search = "") => ["flask", "libretas", role, page, pageSize, search],
  detail: (id) => ["flask", "libreta", id],
  solicitantes: (search, page) => ["flask", "solicitantes-sin-libreta", search, page],
  grupos: ["flask", "grupos"],
  tipos: ["flask", "tipos-libreta"],
  parte: ["flask", "libretas", "parte"],
};

export const getLibretas = ({ page = 1, pageSize = 50, search = "", signal } = {}) =>
  flaskApi.get("/libretas/", { params: { page, page_size: pageSize, q: search }, signal });
export const getLibreta = (id, { signal } = {}) => flaskApi.get(`/libretas/${id}`, { signal });
export const getSolicitantesSinLibreta = ({ search = "", page = 1, signal } = {}) =>
  flaskApi.get("/solicitantes/sin-libreta", { params: { q: search, page, page_size: 50 }, signal });
export const getGrupos = ({ signal } = {}) => flaskApi.get("/grupos/", { signal });
export const getTiposLibreta = ({ signal } = {}) => flaskApi.get("/tipos-libretas/", { signal });
export const createSolicitante = (data) => flaskApi.post("/solicitantes/", data);
export const createLibreta = (data) => flaskApi.post("/libretas/", data);
export const updateLibretaContenido = (id, data) => flaskApi.put(`/libretas/${id}/contenido`, data);
export const setLibretaEstado = (id, estado) => flaskApi.patch(`/libretas/${id}/estado`, { estado });
export const getParte = ({ signal } = {}) => flaskApi.get("/libretas/parte", { signal });

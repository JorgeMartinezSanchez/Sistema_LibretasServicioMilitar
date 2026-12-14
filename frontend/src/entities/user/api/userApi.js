import { http } from "@/shared/api";

export const userKeys = {
  all: ["users"],
  list: (params) => ["users", "list", params],
};

/**
 * GET /api/users/?page=&page_size=&search=&role=&is_active=&ordering=
 * -> { count, next, previous, results }
 */
export const getUsers = (params, { signal } = {}) => http.get("/api/users/", { params, signal });

/** POST /api/users/ */
export const createUser = (data) => http.post("/api/users/", data);
export const getAvailableMilitaries = ({ signal, search } = {}) => http.get("/api/militares/", { params: { q: search }, signal });
export const getRanks = ({ signal } = {}) => http.get("/api/rangos/", { signal });
export const createMilitary = (data) => http.post("/api/militares/", data);

/** PATCH /api/users/:id/ */
export const updateUser = (id, data) => http.patch(`/api/users/${id}/`, data);

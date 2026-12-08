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

/** PATCH /api/users/:id/ */
export const updateUser = (id, data) => http.patch(`/api/users/${id}/`, data);

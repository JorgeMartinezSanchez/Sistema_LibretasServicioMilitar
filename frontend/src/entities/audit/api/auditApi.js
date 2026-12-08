import { http } from "@/shared/api";

export const auditKeys = {
  all: ["audit"],
  list: (params) => ["audit", "list", params],
};

/**
 * GET /api/audit/?page=&page_size=&search=&action=&entity=&date_from=&date_to=&ordering=
 * -> { count, next, previous, results }
 */
export const getAuditLog = (params, { signal } = {}) => http.get("/api/audit/", { params, signal });

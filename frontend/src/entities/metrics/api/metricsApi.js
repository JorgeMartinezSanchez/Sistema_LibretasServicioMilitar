import { http } from "@/shared/api";

export const metricsKeys = {
  all: ["metrics"],
  summary: (days) => ["metrics", "summary", days],
};

/**
 * GET /api/metrics/summary/?days=7|30|90
 * Si las métricas terminan viviendo en Flask (servicios.dominio.com), basta con
 * pasar { baseUrl: FLASK_URL } aquí; el resto del panel no cambia.
 */
export const getMetricsSummary = (days, { signal } = {}) =>
  http.get("/api/metrics/summary/", { params: { days }, signal });

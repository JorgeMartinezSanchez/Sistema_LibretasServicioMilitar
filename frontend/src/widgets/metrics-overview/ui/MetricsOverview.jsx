import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { getMetricsSummary, metricsKeys } from "@/entities/metrics";
import { ROLE_LABELS } from "@/entities/user";
import { formatDateTime, formatNumber } from "@/shared/lib";
import { QueryState, Spinner } from "@/shared/ui";
import "./MetricsOverview.css";

const RANGES = [7, 30, 90];
// Una sola serie por gráfico -> un solo tono (oliva), sin leyenda.
const MARK = "#4b5320";
const GRID = "#e4dfcd";
const AXIS = { fontSize: 12, fill: "#5d6150" };

function StatTile({ label, value, hint }) {
  return (
    <div className="metrics-tile">
      <span className="metrics-tile__label">{label}</span>
      <span className="metrics-tile__value">{formatNumber(value)}</span>
      {hint && <span className="metrics-tile__hint">{hint}</span>}
    </div>
  );
}

/** Tarjeta de gráfico con su tabla equivalente (accesible / lectores de pantalla). */
function ChartCard({ title, rows, columns, children }) {
  return (
    <figure className="metrics-card">
      <figcaption className="metrics-card__title">{title}</figcaption>
      <div className="metrics-card__chart" aria-hidden="true">
        {children}
      </div>
      <details className="metrics-card__table">
        <summary>Ver como tabla</summary>
        <table className="ui-table">
          <thead>
            <tr>
              {columns.map((c) => (
                <th key={c.key} scope="col">
                  {c.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>
                {columns.map((c) => (
                  <td key={c.key}>{c.format ? c.format(row[c.key]) : row[c.key]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </figure>
  );
}

const tooltipStyle = { borderRadius: 8, border: "1px solid #d9d3bf", fontSize: 13 };
const shortDate = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7);

export function MetricsOverview() {
  const [days, setDays] = useState(30);
  const query = useQuery({
    queryKey: metricsKeys.summary(days),
    queryFn: ({ signal }) => getMetricsSummary(days, { signal }),
    placeholderData: (prev) => prev,
    refetchInterval: 60_000, // se actualiza sola cada minuto
  });
  const data = query.data;
  const roles = data?.usuarios_por_rol.map((r) => ({ ...r, label: ROLE_LABELS[r.role] ?? r.role })) ?? [];

  return (
    <section aria-labelledby="metrics-title">
      <h2 id="metrics-title" className="ui-visually-hidden">
        Indicadores
      </h2>
      <div className="ui-filters">
        <div role="group" aria-label="Periodo" className="metrics-range">
          {RANGES.map((r) => (
            <button key={r} type="button" aria-pressed={days === r} onClick={() => setDays(r)}>
              {r} días
            </button>
          ))}
        </div>
        {query.isFetching && !query.isPending && <Spinner size="sm" label="Actualizando…" />}
        {data && <span className="metrics-updated">Actualizado: {formatDateTime(data.generated_at)}</span>}
      </div>

      <QueryState query={query} loadingLabel="Cargando métricas…">
        {data && (
          <div className={query.isPlaceholderData ? "metrics--stale" : undefined}>
            <div className="metrics-tiles">
              <StatTile label="Libretas registradas" value={data.total_libretas} />
              <StatTile label="Usuarios" value={data.total_usuarios} hint={`${formatNumber(data.usuarios_activos)} activos`} />
              <StatTile label={`Eventos (últimos ${data.days} días)`} value={data.eventos_periodo} />
            </div>

            <div className="metrics-grid">
              <ChartCard
                title={`Actividad diaria (últimos ${data.days} días)`}
                rows={data.actividad_diaria}
                columns={[
                  { key: "fecha", label: "Fecha" },
                  { key: "total", label: "Eventos", format: formatNumber },
                ]}
              >
                <ResponsiveContainer width="100%" height={260}>
                  <LineChart data={data.actividad_diaria} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
                    <CartesianGrid stroke={GRID} vertical={false} />
                    <XAxis dataKey="fecha" tickFormatter={shortDate} tick={AXIS} tickLine={false} axisLine={{ stroke: GRID }} minTickGap={24} />
                    <YAxis tick={AXIS} tickLine={false} axisLine={false} width={44} tickFormatter={formatNumber} />
                    <Tooltip contentStyle={tooltipStyle} formatter={(v) => [formatNumber(v), "Eventos"]} labelFormatter={(l) => `Fecha: ${l}`} />
                    <Line type="monotone" dataKey="total" stroke={MARK} strokeWidth={2} dot={false} activeDot={{ r: 5 }} />
                  </LineChart>
                </ResponsiveContainer>
              </ChartCard>

              <ChartCard
                title="Libretas por estado"
                rows={data.libretas_por_estado}
                columns={[
                  { key: "label", label: "Estado" },
                  { key: "total", label: "Libretas", format: formatNumber },
                ]}
              >
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={data.libretas_por_estado} layout="vertical" margin={{ top: 0, right: 16, bottom: 0, left: 0 }}>
                    <CartesianGrid stroke={GRID} horizontal={false} />
                    <XAxis type="number" tick={AXIS} tickLine={false} axisLine={false} tickFormatter={formatNumber} />
                    <YAxis type="category" dataKey="label" tick={AXIS} tickLine={false} axisLine={false} width={150} />
                    <Tooltip contentStyle={tooltipStyle} cursor={{ fill: "rgba(75,83,32,0.08)" }} formatter={(v) => [formatNumber(v), "Libretas"]} />
                    <Bar dataKey="total" fill={MARK} radius={[0, 4, 4, 0]} barSize={16} />
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>

              <ChartCard
                title="Usuarios por rol"
                rows={roles}
                columns={[
                  { key: "label", label: "Rol" },
                  { key: "total", label: "Usuarios", format: formatNumber },
                ]}
              >
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={roles} layout="vertical" margin={{ top: 0, right: 16, bottom: 0, left: 0 }}>
                    <CartesianGrid stroke={GRID} horizontal={false} />
                    <XAxis type="number" tick={AXIS} tickLine={false} axisLine={false} tickFormatter={formatNumber} />
                    <YAxis type="category" dataKey="label" tick={AXIS} tickLine={false} axisLine={false} width={110} />
                    <Tooltip contentStyle={tooltipStyle} cursor={{ fill: "rgba(75,83,32,0.08)" }} formatter={(v) => [formatNumber(v), "Usuarios"]} />
                    <Bar dataKey="total" fill={MARK} radius={[0, 4, 4, 0]} barSize={16} />
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>
            </div>
          </div>
        )}
      </QueryState>
    </section>
  );
}

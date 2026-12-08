import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { AUDIT_ACTION_OPTIONS, AUDIT_ENTITY_OPTIONS, AuditActionBadge, auditKeys, getAuditLog } from "@/entities/audit";
import { formatDateTime, useListParams } from "@/shared/lib";
import { Button, DataTable, EmptyState, Pagination, QueryState, SearchInput, Spinner } from "@/shared/ui";

const DEFAULT_PARAMS = { page: 1, page_size: 25, search: "", action: "", entity: "", date_from: "", date_to: "", ordering: "-timestamp" };

const columns = [
  { accessorKey: "timestamp", header: "Fecha y hora", meta: { sortKey: "timestamp" }, cell: ({ getValue }) => formatDateTime(getValue()) },
  { accessorKey: "actor", header: "Usuario", meta: { sortKey: "actor" } },
  { accessorKey: "action", header: "Acción", meta: { sortKey: "action" }, cell: ({ getValue }) => <AuditActionBadge action={getValue()} /> },
  {
    accessorKey: "entity",
    header: "Recurso",
    meta: { sortKey: "entity" },
    cell: ({ row }) => (row.original.entity_id ? `${row.original.entity} #${row.original.entity_id}` : row.original.entity),
  },
  { accessorKey: "detail", header: "Detalle", cell: ({ getValue }) => getValue() || "—" },
  { accessorKey: "ip", header: "IP" },
];

const EMPTY_ROWS = [];

export function AuditLog() {
  const { params, setParams, resetParams } = useListParams(DEFAULT_PARAMS);

  const query = useQuery({
    queryKey: auditKeys.list(params),
    queryFn: ({ signal }) => getAuditLog(params, { signal }),
    placeholderData: keepPreviousData,
  });

  const hasFilters = params.search || params.action || params.entity || params.date_from || params.date_to;
  const invalidRange = params.date_from && params.date_to && params.date_from > params.date_to;

  return (
    <section aria-labelledby="audit-title">
      <h2 id="audit-title" className="ui-visually-hidden">
        Registro de auditoría
      </h2>
      <div className="ui-filters" role="search">
        <SearchInput value={params.search} onChange={(search) => setParams({ search })} label="Buscar en auditoría" placeholder="Buscar por usuario, detalle, recurso o IP…" />
        <label>
          Acción
          <select value={params.action} onChange={(e) => setParams({ action: e.target.value })}>
            <option value="">Todas</option>
            {AUDIT_ACTION_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Recurso
          <select value={params.entity} onChange={(e) => setParams({ entity: e.target.value })}>
            <option value="">Todos</option>
            {AUDIT_ENTITY_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Desde
          <input type="date" value={params.date_from} max={params.date_to || undefined} onChange={(e) => setParams({ date_from: e.target.value })} />
        </label>
        <label>
          Hasta
          <input type="date" value={params.date_to} min={params.date_from || undefined} onChange={(e) => setParams({ date_to: e.target.value })} />
        </label>
        {hasFilters && (
          <Button variant="ghost" onClick={resetParams}>
            Limpiar filtros
          </Button>
        )}
        {query.isFetching && !query.isPending && <Spinner size="sm" label="Actualizando…" />}
      </div>
      {invalidRange && (
        <p className="ui-form__alert" role="alert" style={{ marginBottom: "1rem" }}>
          La fecha "Desde" no puede ser posterior a "Hasta".
        </p>
      )}

      <QueryState
        query={query}
        loadingLabel="Cargando auditoría…"
        isEmpty={(data) => data.count === 0}
        empty={
          <EmptyState
            title="No hay eventos que coincidan"
            description="Prueba con otro rango de fechas o quita los filtros."
            action={hasFilters && <Button variant="secondary" onClick={resetParams}>Limpiar filtros</Button>}
          />
        }
      >
        {query.isError && (
          <p className="ui-form__alert" role="alert">
            {query.error.message}{" "}
            <Button variant="ghost" onClick={() => query.refetch()}>
              Reintentar
            </Button>
          </p>
        )}
        <DataTable
          caption="Eventos de auditoría"
          columns={columns}
          data={query.data?.results ?? EMPTY_ROWS}
          ordering={params.ordering}
          onOrderingChange={(ordering) => setParams({ ordering })}
          isFetching={query.isPlaceholderData}
        />
        <Pagination
          page={params.page}
          pageSize={params.page_size}
          count={query.data?.count}
          onPageChange={(page) => setParams({ page })}
          onPageSizeChange={(page_size) => setParams({ page_size })}
        />
      </QueryState>
    </section>
  );
}

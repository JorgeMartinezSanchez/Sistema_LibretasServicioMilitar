import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { EditUserButton } from "@/features/user/edit";
import { ROLE_OPTIONS, RoleBadge, UserStatusBadge, getUsers, userKeys } from "@/entities/user";
import { formatDate, formatDateTime, useListParams } from "@/shared/lib";
import { Button, DataTable, EmptyState, Pagination, QueryState, SearchInput, Spinner } from "@/shared/ui";

const DEFAULT_PARAMS = { page: 1, page_size: 25, search: "", role: "", is_active: "", ordering: "-date_joined" };

const columns = [
  { accessorKey: "username", header: "Usuario", meta: { sortKey: "username" } },
  { accessorKey: "full_name", header: "Nombre", meta: { sortKey: "full_name" } },
  { accessorKey: "email", header: "Correo", meta: { sortKey: "email" } },
  { accessorKey: "role", header: "Rol", meta: { sortKey: "role" }, cell: ({ getValue }) => <RoleBadge role={getValue()} /> },
  { accessorKey: "is_active", header: "Estado", cell: ({ getValue }) => <UserStatusBadge active={getValue()} /> },
  { accessorKey: "last_login", header: "Último acceso", meta: { sortKey: "last_login" }, cell: ({ getValue }) => formatDateTime(getValue()) },
  { accessorKey: "date_joined", header: "Alta", meta: { sortKey: "date_joined" }, cell: ({ getValue }) => formatDate(getValue()) },
  { id: "actions", header: "Acciones", cell: ({ row }) => <EditUserButton user={row.original} /> },
];

const EMPTY_ROWS = [];

export function UsersTable() {
  const { params, setParams, resetParams } = useListParams(DEFAULT_PARAMS);

  // Cada combinación de filtros es una entrada distinta en la caché:
  // si llegan respuestas viejas tarde, se guardan en su propia clave y la
  // tabla solo muestra la del filtro actual ("gana el último filtro").
  const query = useQuery({
    queryKey: userKeys.list(params),
    queryFn: ({ signal }) => getUsers(params, { signal }),
    placeholderData: keepPreviousData,
  });

  const hasFilters = params.search || params.role || params.is_active;

  return (
    <section aria-labelledby="users-table-title">
      <h2 id="users-table-title" className="ui-visually-hidden">
        Lista de usuarios
      </h2>
      <div className="ui-filters" role="search">
        <SearchInput value={params.search} onChange={(search) => setParams({ search })} label="Buscar usuarios" placeholder="Buscar por usuario, nombre o correo…" />
        <label>
          Rol
          <select value={params.role} onChange={(e) => setParams({ role: e.target.value })}>
            <option value="">Todos</option>
            {ROLE_OPTIONS.map((r) => (
              <option key={r.value} value={r.value}>
                {r.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Estado
          <select value={params.is_active} onChange={(e) => setParams({ is_active: e.target.value })}>
            <option value="">Todos</option>
            <option value="true">Activos</option>
            <option value="false">Inactivos</option>
          </select>
        </label>
        {hasFilters && (
          <Button variant="ghost" onClick={resetParams}>
            Limpiar filtros
          </Button>
        )}
        {query.isFetching && !query.isPending && <Spinner size="sm" label="Actualizando…" />}
      </div>

      <QueryState
        query={query}
        loadingLabel="Cargando usuarios…"
        isEmpty={(data) => data.count === 0}
        empty={
          <EmptyState
            title="No hay usuarios que coincidan"
            description="Prueba con otra búsqueda o quita los filtros."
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
          caption="Usuarios del sistema"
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

import { Button } from "./Button";
import { Spinner } from "./Spinner";

export function LoadingState({ label = "Cargando…" }) {
  return (
    <div className="ui-state" role="status" aria-live="polite">
      <Spinner label="" />
      <p>{label}</p>
    </div>
  );
}

export function EmptyState({ title = "Sin resultados", description, action }) {
  return (
    <div className="ui-state">
      <p className="ui-state__title">{title}</p>
      {description && <p className="ui-state__text">{description}</p>}
      {action}
    </div>
  );
}

export function ErrorState({ error, onRetry, retrying = false }) {
  return (
    <div className="ui-state ui-state--error" role="alert">
      <p className="ui-state__title">No se pudieron cargar los datos</p>
      <p className="ui-state__text">{error?.message ?? "Error desconocido."}</p>
      {onRetry && (
        <Button variant="secondary" onClick={onRetry} loading={retrying}>
          Reintentar
        </Button>
      )}
    </div>
  );
}

/**
 * Elige qué mostrar según el estado de una query de TanStack Query:
 * cargando -> error (con reintentar) -> vacío -> contenido.
 */
export function QueryState({ query, isEmpty, empty, loadingLabel, children }) {
  if (query.isPending) return <LoadingState label={loadingLabel} />;
  if (query.isError && !query.data)
    return <ErrorState error={query.error} onRetry={() => query.refetch()} retrying={query.isFetching} />;
  if (isEmpty?.(query.data)) return empty ?? <EmptyState />;
  return children;
}

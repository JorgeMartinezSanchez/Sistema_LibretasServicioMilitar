import { Button, SearchInput, Spinner } from "@/shared/ui";

export function LibretaSearchBar({ value, onChange, onClear, isFetching = false }) {
  return (
    <div className="ui-filters" role="search">
      <SearchInput
        value={value}
        onChange={onChange}
        label="Buscar por nombre completo"
        placeholder="Buscar por nombre completo (nombres y apellidos)…"
      />
      {value && (
        <Button variant="ghost" onClick={onClear}>
          Limpiar
        </Button>
      )}
      {isFetching && <Spinner size="sm" label="Buscando…" />}
    </div>
  );
}

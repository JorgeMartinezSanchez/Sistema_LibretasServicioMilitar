import { tableFeatures, useTable } from "@tanstack/react-table";

// La paginación, el filtrado y el orden los hace el servidor:
// la tabla solo se usa para describir columnas y renderizar celdas.
const features = tableFeatures({});
const getRowId = (row) => String(row.id);

function nextOrdering(current, key) {
  if (current === key) return `-${key}`;
  if (current === `-${key}`) return "";
  return key;
}

/**
 * Tabla genérica con orden en servidor.
 * Columnas ordenables: `meta: { sortKey: "campo" }`.
 * `ordering` usa el formato de Django REST Framework: "campo" o "-campo".
 */
export function DataTable({ columns, data, ordering, onOrderingChange, caption, isFetching }) {
  const table = useTable({ features, columns, data, getRowId });

  return (
    <div className={`ui-table-wrap ${isFetching ? "ui-table-wrap--fetching" : ""}`} aria-busy={isFetching || undefined}>
      <table className="ui-table">
        {caption && <caption className="ui-visually-hidden">{caption}</caption>}
        <thead>
          {table.getHeaderGroups().map((group) => (
            <tr key={group.id}>
              {group.headers.map((header) => {
                const sortKey = header.column.columnDef.meta?.sortKey;
                const direction = ordering === sortKey ? "ascending" : ordering === `-${sortKey}` ? "descending" : undefined;
                const content = header.isPlaceholder ? null : <table.FlexRender header={header} />;
                return (
                  <th key={header.id} scope="col" aria-sort={sortKey ? (direction ?? "none") : undefined}>
                    {sortKey ? (
                      <button type="button" className="ui-table__sort" onClick={() => onOrderingChange(nextOrdering(ordering, sortKey))}>
                        {content}
                        <span aria-hidden="true" className="ui-table__sort-icon">
                          {direction === "ascending" ? "▲" : direction === "descending" ? "▼" : "↕"}
                        </span>
                      </button>
                    ) : (
                      content
                    )}
                  </th>
                );
              })}
            </tr>
          ))}
        </thead>
        <tbody>
          {table.getRowModel().rows.map((row) => (
            <tr key={row.id}>
              {row.getAllCells().map((cell) => (
                <td key={cell.id} data-label={typeof cell.column.columnDef.header === "string" ? cell.column.columnDef.header : undefined}>
                  <table.FlexRender cell={cell} />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

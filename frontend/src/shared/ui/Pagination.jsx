import { formatNumber } from "@/shared/lib";

const PAGE_SIZES = [10, 25, 50, 100];

export function Pagination({ page, pageSize, count, onPageChange, onPageSizeChange, disabled }) {
  const totalPages = Math.max(1, Math.ceil((count ?? 0) / pageSize));
  const from = count ? (page - 1) * pageSize + 1 : 0;
  const to = Math.min(page * pageSize, count ?? 0);

  return (
    <nav className="ui-pagination" aria-label="Paginación">
      <p className="ui-pagination__info" aria-live="polite">
        {formatNumber(from)}–{formatNumber(to)} de {formatNumber(count ?? 0)}
      </p>
      <label className="ui-pagination__size">
        Filas
        <select value={pageSize} onChange={(e) => onPageSizeChange(Number(e.target.value))} disabled={disabled}>
          {PAGE_SIZES.map((size) => (
            <option key={size} value={size}>
              {size}
            </option>
          ))}
        </select>
      </label>
      <div className="ui-pagination__buttons">
        <button type="button" onClick={() => onPageChange(1)} disabled={disabled || page <= 1} aria-label="Primera página">
          «
        </button>
        <button type="button" onClick={() => onPageChange(page - 1)} disabled={disabled || page <= 1} aria-label="Página anterior">
          ‹
        </button>
        <span className="ui-pagination__current">
          Página {formatNumber(page)} de {formatNumber(totalPages)}
        </span>
        <button type="button" onClick={() => onPageChange(page + 1)} disabled={disabled || page >= totalPages} aria-label="Página siguiente">
          ›
        </button>
        <button type="button" onClick={() => onPageChange(totalPages)} disabled={disabled || page >= totalPages} aria-label="Última página">
          »
        </button>
      </div>
    </nav>
  );
}

import { useCallback, useMemo } from "react";
import { useSearchParams } from "react-router-dom";

/**
 * Estado de una lista (página, tamaño, orden y filtros) guardado en la URL.
 * - Recargar la página o compartir el enlace conserva los filtros.
 * - Cambiar cualquier filtro vuelve a la página 1.
 * - Los valores iguales al valor por defecto no se escriben en la URL.
 * `defaults` debe ser un objeto constante (definido fuera del componente).
 */
export function useListParams(defaults) {
  const [searchParams, setSearchParams] = useSearchParams();

  const params = useMemo(() => {
    const result = { ...defaults };
    for (const key of Object.keys(defaults)) {
      const value = searchParams.get(key);
      if (value !== null) result[key] = value;
    }
    result.page = Number(result.page) || 1;
    result.page_size = Number(result.page_size) || 25;
    return result;
  }, [searchParams, defaults]);

  const setParams = useCallback(
    (patch) => {
      setSearchParams(
        (prev) => {
          const next = new URLSearchParams(prev);
          const touchesFilters = Object.keys(patch).some((k) => k !== "page");
          const merged = { ...patch };
          if (touchesFilters && !("page" in patch)) merged.page = 1;
          for (const [key, value] of Object.entries(merged)) {
            if (value === "" || value === null || value === undefined || String(value) === String(defaults[key])) next.delete(key);
            else next.set(key, String(value));
          }
          return next;
        },
        { replace: true },
      );
    },
    [setSearchParams, defaults],
  );

  const resetParams = useCallback(() => setSearchParams({}, { replace: true }), [setSearchParams]);

  return { params, setParams, resetParams };
}

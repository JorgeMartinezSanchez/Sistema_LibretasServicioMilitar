import { USE_MOCKS } from "@/shared/config";

/** Aviso visible cuando los datos vienen del backend falso (modo mock). */
export function DataSourceBadge({ className = "" }) {
  if (!USE_MOCKS) return null;
  return (
    <span className={`ui-badge ui-badge--amber ${className}`} title="El frontend no está conectado a Django: los datos son de prueba.">
      Datos de prueba
    </span>
  );
}

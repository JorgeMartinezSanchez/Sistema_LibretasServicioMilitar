/**
 * Lleva los errores del backend (400 con errores por campo) a react-hook-form.
 * Los valores escritos por el usuario se conservan; solo se marcan los campos.
 * Lo que no corresponde a un campo conocido se muestra como error general (root).
 */
export function applyServerErrors(error, setError, fieldNames) {
  const fieldErrors = error?.fieldErrors ?? {};
  let applied = false;
  for (const [field, message] of Object.entries(fieldErrors)) {
    if (fieldNames.includes(field)) {
      setError(field, { type: "server", message });
      applied = true;
    }
  }
  if (!applied) setError("root.server", { type: "server", message: error?.message ?? "Error inesperado." });
}

import { useId } from "react";

/**
 * Campo de formulario accesible: etiqueta asociada, mensaje de error
 * enlazado con aria-describedby y aria-invalid.
 * `children` recibe las props de accesibilidad para el control.
 */
export function Field({ label, error, hint, children }) {
  const id = useId();
  const errorId = `${id}-error`;
  const hintId = `${id}-hint`;
  const describedBy = [error && errorId, hint && hintId].filter(Boolean).join(" ") || undefined;

  return (
    <div className={`ui-field ${error ? "ui-field--invalid" : ""}`}>
      <label className="ui-field__label" htmlFor={id}>
        {label}
      </label>
      {children({ id, "aria-invalid": error ? true : undefined, "aria-describedby": describedBy })}
      {hint && !error && (
        <p className="ui-field__hint" id={hintId}>
          {hint}
        </p>
      )}
      {error && (
        <p className="ui-field__error" id={errorId}>
          {error}
        </p>
      )}
    </div>
  );
}

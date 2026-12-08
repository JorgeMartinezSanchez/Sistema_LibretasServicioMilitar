export function Spinner({ size = "md", label = "Cargando…" }) {
  return (
    <span className={`ui-spinner ui-spinner--${size}`} role={label ? "status" : undefined}>
      <span className="ui-spinner__circle" aria-hidden="true" />
      {label && <span className="ui-visually-hidden">{label}</span>}
    </span>
  );
}

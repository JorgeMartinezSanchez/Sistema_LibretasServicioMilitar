import { Spinner } from "./Spinner";

/** Botón base. variant: primary | secondary | danger | ghost */
export function Button({ variant = "primary", loading = false, disabled, children, className = "", type = "button", ...props }) {
  return (
    <button
      type={type}
      className={`ui-button ui-button--${variant} ${className}`}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      {...props}
    >
      {loading && <Spinner size="sm" label="" />}
      {children}
    </button>
  );
}

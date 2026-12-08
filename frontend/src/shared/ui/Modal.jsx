import { useEffect, useId, useRef } from "react";

/**
 * Diálogo modal basado en <dialog> nativo: atrapa el foco, se cierra con Esc
 * y devuelve el foco al elemento que lo abrió.
 */
export function Modal({ open, title, onClose, children, footer }) {
  const ref = useRef(null);
  const titleId = useId();

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      className="ui-modal"
      aria-labelledby={titleId}
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === ref.current) onClose(); // clic en el fondo
      }}
    >
      {open && (
        <div className="ui-modal__content">
          <header className="ui-modal__header">
            <h2 id={titleId}>{title}</h2>
            <button type="button" className="ui-modal__close" onClick={onClose} aria-label="Cerrar">
              ×
            </button>
          </header>
          <div className="ui-modal__body">{children}</div>
          {footer && <footer className="ui-modal__footer">{footer}</footer>}
        </div>
      )}
    </dialog>
  );
}

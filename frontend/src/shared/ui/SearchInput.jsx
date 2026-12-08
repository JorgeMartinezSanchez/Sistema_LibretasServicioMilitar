import { useEffect, useRef, useState } from "react";

/**
 * Buscador con debounce: lo tecleado se guarda en estado local (no se pierde
 * nada) y solo se avisa al padre cuando el usuario deja de escribir 350 ms.
 */
export function SearchInput({ value, onChange, label = "Buscar", placeholder = "Buscar…", delay = 350 }) {
  const [text, setText] = useState(value);
  const [prevValue, setPrevValue] = useState(value);
  const timer = useRef(null);

  // Si el valor cambia desde fuera (p. ej. "Limpiar filtros"), se sincroniza.
  if (value !== prevValue) {
    setPrevValue(value);
    setText(value);
  }

  useEffect(() => () => clearTimeout(timer.current), []);

  const handleChange = (e) => {
    const next = e.target.value;
    setText(next);
    clearTimeout(timer.current);
    timer.current = setTimeout(() => onChange(next.trim()), delay);
  };

  return (
    <label className="ui-search">
      <span className="ui-visually-hidden">{label}</span>
      <input type="search" value={text} placeholder={placeholder} onChange={handleChange} />
    </label>
  );
}

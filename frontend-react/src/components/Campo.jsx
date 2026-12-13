/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: Campo
 *
 * Qué hace: envuelve un control de formulario con su etiqueta y, debajo,
 * el mensaje de error del cliente o del servidor para ese campo.
 * Props:
 *  - id: identificador del control (une la etiqueta con el campo).
 *  - etiqueta: texto de la etiqueta.
 *  - error (opcional): mensaje que se muestra bajo el control.
 *  - children: el control (input, textarea, etc.).
 * Por qué existe: evita repetir el mismo bloque etiqueta + control + error en
 * cada formulario y mantiene los errores siempre junto a su campo.
 */
export default function Campo({ id, etiqueta, error, children }) {
  return (
    <div className="mc-campo">
      <label className="mc-label" htmlFor={id}>{etiqueta}</label>
      {children}
      {error && <p className="mc-error" id={`${id}-error`}>{error}</p>}
    </div>
  );
}

/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: Alerta
 *
 * Qué hace: muestra un mensaje de éxito (verde) o de error (rojo).
 * Props:
 *  - tipo: "exito" | "error" (por defecto "error").
 *  - children: texto del mensaje. Si no hay texto, no dibuja nada.
 *  - onCerrar (opcional): si se envía, aparece un botón para descartarla.
 * Por qué existe: todos los formularios y vistas avisan el resultado de la
 * misma forma, y los lectores de pantalla la anuncian por su rol.
 */
export default function Alerta({ tipo = "error", children, onCerrar }) {
  if (!children) return null;
  const esExito = tipo === "exito";
  return (
    <div className={esExito ? "mc-alert-ok" : "mc-alert"} role={esExito ? "status" : "alert"}>
      <span className="mc-alert-icon" aria-hidden="true">{esExito ? "✓" : "!"}</span>
      <span className="mc-alert-texto">{children}</span>
      {onCerrar && (
        <button type="button" className="mc-alert-cerrar" onClick={onCerrar} aria-label="Cerrar mensaje">
          ×
        </button>
      )}
    </div>
  );
}

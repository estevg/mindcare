/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: Cargando
 *
 * Qué hace: muestra un indicador giratorio con un texto mientras llegan datos.
 * Props:
 *  - texto (opcional): mensaje junto al indicador, por defecto "Cargando...".
 * Por qué existe: la persona debe saber que la pantalla está esperando a la API
 * y no que quedó vacía.
 */
export default function Cargando({ texto = "Cargando..." }) {
  return (
    <div className="mc-cargando" role="status" aria-live="polite">
      <span className="mc-spinner" aria-hidden="true" />
      <span>{texto}</span>
    </div>
  );
}

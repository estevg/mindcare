/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: MenuNavegacion
 *
 * Qué hace: pestañas para moverse entre Panel, Evaluación, Diario, Actividades
 * y Recomendaciones. La pestaña activa se resalta.
 * Props:
 *  - activa: clave de la pestaña actual.
 *  - onCambiar(clave): función que se llama al elegir otra pestaña.
 * Por qué existe: la navegación se resuelve con estado, sin librerías de
 * rutas; en el celular las pestañas se desplazan horizontalmente.
 */
const PESTANAS = [
  { clave: "panel", texto: "Panel" },
  { clave: "evaluacion", texto: "Evaluación" },
  { clave: "diario", texto: "Diario" },
  { clave: "actividades", texto: "Actividades" },
  { clave: "recomendaciones", texto: "Recomendaciones" },
];

export default function MenuNavegacion({ activa, onCambiar }) {
  return (
    <nav className="mc-menu" aria-label="Secciones de MindCare">
      {PESTANAS.map((pestana) => (
        <button
          key={pestana.clave}
          type="button"
          className={`mc-pestana${activa === pestana.clave ? " activa" : ""}`}
          aria-current={activa === pestana.clave ? "page" : undefined}
          onClick={() => onCambiar(pestana.clave)}
        >
          {pestana.texto}
        </button>
      ))}
    </nav>
  );
}

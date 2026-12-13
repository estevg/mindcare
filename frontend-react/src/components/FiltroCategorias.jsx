/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: FiltroCategorias
 *
 * Qué hace: botones para filtrar las actividades por categoría
 * (Todas, Respiración, Mindfulness y Journaling).
 * Props:
 *  - categorias: lista de nombres de categoría.
 *  - seleccionada: categoría activa ("" significa Todas).
 *  - onCambiar(categoria): función que se llama al elegir una.
 * Por qué existe: la API ya filtra con ?categoria=, y este control le da a
 * la persona una forma directa de usarlo.
 */
export default function FiltroCategorias({ categorias, seleccionada, onCambiar }) {
  const opciones = [{ valor: "", texto: "Todas" }, ...categorias.map((c) => ({ valor: c, texto: c }))];
  return (
    <div className="mc-filtros" role="group" aria-label="Filtrar por categoría">
      {opciones.map(({ valor, texto }) => (
        <button
          key={texto}
          type="button"
          className={`mc-pill${seleccionada === valor ? " on" : ""}`}
          aria-pressed={seleccionada === valor}
          onClick={() => onCambiar(valor)}
        >
          {texto}
        </button>
      ))}
    </div>
  );
}

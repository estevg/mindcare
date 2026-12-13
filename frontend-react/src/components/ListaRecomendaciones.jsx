/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: ListaRecomendaciones
 *
 * Qué hace: muestra las recomendaciones que la API generó a partir de las
 * evaluaciones, con su fecha, el motivo y la actividad sugerida.
 * Props:
 *  - recomendaciones: lista que entrega la API (la más reciente primero).
 *  - limite (opcional): muestra solo las primeras N.
 * Por qué existe: conecta lo que la persona registró con una acción concreta
 * que puede hacer.
 */
import { formatearFecha } from "../utils/validaciones.js";

export default function ListaRecomendaciones({ recomendaciones, limite }) {
  const items = limite ? recomendaciones.slice(0, limite) : recomendaciones;

  if (items.length === 0) {
    return <p className="mc-vacio">Aún no tienes recomendaciones. Aparecen cuando una evaluación muestra ansiedad o estrés altos, o un ánimo bajo.</p>;
  }

  return (
    <ul className="mc-lista">
      {items.map((item) => (
        <li key={item.id} className="mc-card mc-recomendacion">
          <div className="mc-entrada-cabecera">
            <span className="mc-chip categoria-recomendada">{item.actividad.categoria}</span>
            <span className="mc-fecha">{formatearFecha(item.fecha)}</span>
          </div>
          <h3 className="mc-title-3">{item.actividad.titulo}</h3>
          <p>{item.motivo}</p>
          <p className="mc-fecha">Duración: {item.actividad.duracion} min</p>
        </li>
      ))}
    </ul>
  );
}

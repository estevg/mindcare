/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: HistorialEvaluaciones
 *
 * Qué hace: tabla con fecha, ánimo, ansiedad, estrés y nota de cada evaluación.
 * Props:
 *  - evaluaciones: lista que entrega la API (la más reciente primero).
 *  - limite (opcional): muestra solo las primeras N filas.
 * Por qué existe: permite ver la evolución día a día; en el celular la tabla
 * se desplaza horizontalmente en lugar de romper la pantalla.
 */
import { formatearFecha } from "../utils/validaciones.js";

export default function HistorialEvaluaciones({ evaluaciones, limite }) {
  const filas = limite ? evaluaciones.slice(0, limite) : evaluaciones;

  if (filas.length === 0) {
    return <p className="mc-vacio">Todavía no hay evaluaciones registradas.</p>;
  }

  return (
    <div className="mc-tabla-contenedor">
      <table className="mc-tabla">
        <caption className="mc-solo-lectores">Historial de evaluaciones</caption>
        <thead>
          <tr>
            <th scope="col">Fecha</th>
            <th scope="col">Ánimo</th>
            <th scope="col">Ansiedad</th>
            <th scope="col">Estrés</th>
            <th scope="col">Nota</th>
          </tr>
        </thead>
        <tbody>
          {filas.map((fila) => (
            <tr key={fila.id}>
              <td>{formatearFecha(fila.fecha)}</td>
              <td>{fila.animo}</td>
              <td>{fila.ansiedad}</td>
              <td>{fila.estres}</td>
              <td className="mc-celda-nota">{fila.nota || "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

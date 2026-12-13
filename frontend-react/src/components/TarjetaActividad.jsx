/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: TarjetaActividad
 *
 * Qué hace: muestra una actividad (título, categoría, duración y descripción)
 * con el botón "Marcar como realizada". Cuando ya se marcó, el botón queda
 * deshabilitado con el texto "Realizada".
 * Props:
 *  - actividad: objeto {id, titulo, categoria, duracion, descripcion}.
 *  - realizada: true si ya se marcó en esta sesión.
 *  - onMarcar(id): promesa que registra la actividad en la API.
 * Por qué existe: es la unidad de la lista de actividades y concentra la
 * acción de registrar progreso.
 */
import { useState } from "react";

export default function TarjetaActividad({ actividad, realizada, onMarcar }) {
  const [enviando, setEnviando] = useState(false);

  async function marcar() {
    setEnviando(true);
    try {
      await onMarcar(actividad.id);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <article className="mc-card mc-actividad">
      <div className="mc-entrada-cabecera">
        <span className={`mc-chip categoria-${actividad.categoria.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")}`}>
          {actividad.categoria}
        </span>
        <span className="mc-fecha">{actividad.duracion} min</span>
      </div>
      <h3 className="mc-title-3">{actividad.titulo}</h3>
      <p className="mc-actividad-descripcion">{actividad.descripcion}</p>
      <button type="button" className="btn-mc" onClick={marcar} disabled={enviando || realizada}>
        {realizada ? "Realizada" : enviando ? "Guardando..." : "Marcar como realizada"}
      </button>
    </article>
  );
}

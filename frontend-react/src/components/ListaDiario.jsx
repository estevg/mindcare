/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: ListaDiario
 *
 * Qué hace: lista las entradas del diario con su fecha, emoción y texto, y
 * ofrece los botones Editar y Eliminar. Al eliminar abre un modal propio de
 * confirmación (ModalConfirmacion) antes de borrar.
 * Props:
 *  - entradas: lista que entrega la API.
 *  - onEditar(entrada): pide al padre abrir el formulario en modo edición.
 *  - onEliminar(id): promesa que borra la entrada en la API.
 * Por qué existe: es la parte de lectura, edición y borrado del CRUD del diario.
 * El texto se muestra como texto plano, nunca como HTML, para evitar inyecciones.
 */
import { useState } from "react";
import { formatearFecha } from "../utils/validaciones.js";
import ModalConfirmacion from "./ModalConfirmacion.jsx";

export default function ListaDiario({ entradas, onEditar, onEliminar }) {
  const [pendiente, setPendiente] = useState(null); // entrada a eliminar
  const [eliminando, setEliminando] = useState(false);

  async function confirmar() {
    setEliminando(true);
    try {
      await onEliminar(pendiente.id);
    } finally {
      setEliminando(false);
      setPendiente(null);
    }
  }

  if (entradas.length === 0) {
    return <p className="mc-vacio">Tu diario está vacío. Escribe tu primera entrada.</p>;
  }

  return (
    <>
      <ul className="mc-lista">
        {entradas.map((entrada) => (
          <li key={entrada.id} className="mc-card mc-entrada">
            <div className="mc-entrada-cabecera">
              <span className={`mc-chip emocion-${entrada.emocion.toLowerCase()}`}>{entrada.emocion}</span>
              <span className="mc-fecha">{formatearFecha(entrada.fecha)}</span>
            </div>
            <p className="mc-entrada-texto">{entrada.texto}</p>
            <div className="mc-acciones">
              <button type="button" className="btn-mc-soft btn-pequeno" onClick={() => onEditar(entrada)}>
                Editar
              </button>
              <button type="button" className="btn-mc-soft btn-pequeno btn-soft-peligro" onClick={() => setPendiente(entrada)}>
                Eliminar
              </button>
            </div>
          </li>
        ))}
      </ul>

      {pendiente && (
        <ModalConfirmacion
          titulo="Eliminar entrada"
          mensaje={`¿Seguro que quieres eliminar la entrada del ${formatearFecha(pendiente.fecha)}? Esta acción no se puede deshacer.`}
          textoConfirmar="Eliminar"
          enviando={eliminando}
          onConfirmar={confirmar}
          onCancelar={() => !eliminando && setPendiente(null)}
        />
      )}
    </>
  );
}

/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: ModalConfirmacion
 *
 * Qué hace: ventana propia para confirmar una acción (por ejemplo eliminar una
 * entrada). Se cierra con el botón Cancelar, con la tecla Escape o al pulsar
 * fuera. No usa window.confirm ni alert.
 * Props:
 *  - titulo: encabezado de la ventana.
 *  - mensaje: explicación de lo que va a pasar.
 *  - textoConfirmar (opcional): texto del botón de acción, por defecto "Confirmar".
 *  - enviando (opcional): deshabilita los botones mientras se procesa.
 *  - onConfirmar / onCancelar: funciones de cada botón.
 * Por qué existe: los diálogos del navegador no respetan el estilo de MindCare
 * ni se comportan igual en todos los dispositivos.
 */
import { useEffect, useRef } from "react";

export default function ModalConfirmacion({
  titulo,
  mensaje,
  textoConfirmar = "Confirmar",
  enviando = false,
  onConfirmar,
  onCancelar,
}) {
  const botonCancelar = useRef(null);

  // Enfoca "Cancelar" al abrir (opción segura) y atiende la tecla Escape
  useEffect(() => {
    botonCancelar.current?.focus();
    const alPresionar = (evento) => {
      if (evento.key === "Escape") onCancelar();
    };
    document.addEventListener("keydown", alPresionar);
    return () => document.removeEventListener("keydown", alPresionar);
  }, [onCancelar]);

  return (
    <div className="mc-modal-fondo" onClick={onCancelar}>
      <div
        className="mc-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-titulo"
        onClick={(evento) => evento.stopPropagation()}
      >
        <h2 className="mc-title-2" id="modal-titulo">{titulo}</h2>
        <p>{mensaje}</p>
        <div className="mc-acciones">
          <button type="button" className="btn-mc-outline" ref={botonCancelar} onClick={onCancelar} disabled={enviando}>
            Cancelar
          </button>
          <button type="button" className="btn-mc btn-peligro" onClick={onConfirmar} disabled={enviando}>
            {enviando ? "Eliminando..." : textoConfirmar}
          </button>
        </div>
      </div>
    </div>
  );
}

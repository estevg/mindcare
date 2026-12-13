/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: FormularioEntradaDiario
 *
 * Qué hace: formulario para escribir o editar una entrada del diario. La
 * emoción se elige con botones y el texto admite hasta 2000 caracteres. Sirve
 * para crear y para editar según reciba o no una entrada inicial.
 * Props:
 *  - entradaInicial (opcional): entrada que se está editando.
 *  - onEnviar(datos): promesa que guarda la entrada en la API.
 *  - onCancelar (opcional): sale del modo edición.
 * Por qué existe: un solo formulario cubre crear y editar, así el diseño y las
 * validaciones no se duplican.
 */
import { useState } from "react";
import { ErrorApi } from "../services/api.js";
import { EMOCIONES, hoyISO, validarEntrada } from "../utils/validaciones.js";
import Alerta from "./Alerta.jsx";
import Campo from "./Campo.jsx";

export default function FormularioEntradaDiario({ entradaInicial, onEnviar, onCancelar }) {
  const editando = Boolean(entradaInicial);
  const [datos, setDatos] = useState({
    fecha: entradaInicial?.fecha ?? hoyISO(),
    emocion: entradaInicial?.emocion ?? "",
    texto: entradaInicial?.texto ?? "",
  });
  const [errores, setErrores] = useState({});
  const [errorGeneral, setErrorGeneral] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function enviar(evento) {
    evento.preventDefault();
    setErrorGeneral("");
    const erroresCliente = validarEntrada(datos);
    setErrores(erroresCliente);
    if (Object.keys(erroresCliente).length) return;

    setEnviando(true);
    try {
      await onEnviar({ fecha: datos.fecha, emocion: datos.emocion, texto: datos.texto.trim() });
      if (!editando) setDatos({ fecha: hoyISO(), emocion: "", texto: "" });
    } catch (error) {
      if (error instanceof ErrorApi) {
        setErrores(error.errores);
        setErrorGeneral(Object.keys(error.errores).length ? "" : error.message);
      } else {
        setErrorGeneral("Ocurrió un error inesperado.");
      }
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form className="mc-card mc-form" onSubmit={enviar} noValidate>
      <h2 className="mc-title-2">{editando ? "Editar entrada" : "Nueva entrada"}</h2>
      <Alerta>{errorGeneral}</Alerta>

      <Campo id="diario-fecha" etiqueta="Fecha" error={errores.fecha}>
        <input
          id="diario-fecha"
          type="date"
          max={hoyISO()}
          className={`mc-input${errores.fecha ? " is-invalid" : ""}`}
          value={datos.fecha}
          onChange={(e) => setDatos({ ...datos, fecha: e.target.value })}
        />
      </Campo>

      <div className="mc-campo">
        <span className="mc-label" id="diario-emocion-etiqueta">¿Cómo te sientes?</span>
        <div className="mc-emociones" role="group" aria-labelledby="diario-emocion-etiqueta">
          {EMOCIONES.map((emocion) => (
            <button
              key={emocion}
              type="button"
              className={`mc-pill${datos.emocion === emocion ? " on" : ""}`}
              aria-pressed={datos.emocion === emocion}
              onClick={() => setDatos({ ...datos, emocion })}
            >
              {emocion}
            </button>
          ))}
        </div>
        {errores.emocion && <p className="mc-error">{errores.emocion}</p>}
      </div>

      <Campo id="diario-texto" etiqueta="Escribe lo que quieras recordar" error={errores.texto}>
        <textarea
          id="diario-texto"
          rows={5}
          maxLength={2000}
          className={`mc-input${errores.texto ? " is-invalid" : ""}`}
          value={datos.texto}
          onChange={(e) => setDatos({ ...datos, texto: e.target.value })}
        />
        <span className="mc-contador">{datos.texto.length}/2000</span>
      </Campo>

      <div className="mc-acciones">
        <button type="submit" className="btn-mc" disabled={enviando}>
          {enviando ? "Guardando..." : editando ? "Guardar cambios" : "Guardar entrada"}
        </button>
        {editando && (
          <button type="button" className="btn-mc-outline" onClick={onCancelar} disabled={enviando}>
            Cancelar
          </button>
        )}
      </div>
    </form>
  );
}

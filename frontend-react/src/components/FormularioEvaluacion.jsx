/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: FormularioEvaluacion
 *
 * Qué hace: formulario de la evaluación diaria con tres deslizadores de 0 a 10
 * (ánimo, ansiedad y estrés) que muestran su valor, una fecha y una nota.
 * Valida en el cliente y muestra bajo cada campo los errores de la API
 * (por ejemplo "Ya registraste una evaluación para esa fecha").
 * Props:
 *  - onGuardar(datos): promesa que envía la evaluación a la API.
 * Por qué existe: es el registro diario que alimenta el resumen y las
 * recomendaciones.
 */
import { useState } from "react";
import { ErrorApi } from "../services/api.js";
import { hoyISO, validarEvaluacion } from "../utils/validaciones.js";
import Alerta from "./Alerta.jsx";
import Campo from "./Campo.jsx";

const DESLIZADORES = [
  { campo: "animo", texto: "Ánimo" },
  { campo: "ansiedad", texto: "Ansiedad" },
  { campo: "estres", texto: "Estrés" },
];

export default function FormularioEvaluacion({ onGuardar }) {
  const [datos, setDatos] = useState({ fecha: hoyISO(), animo: 5, ansiedad: 5, estres: 5, nota: "" });
  const [errores, setErrores] = useState({});
  const [errorGeneral, setErrorGeneral] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function enviar(evento) {
    evento.preventDefault();
    setErrorGeneral("");
    const erroresCliente = validarEvaluacion(datos);
    setErrores(erroresCliente);
    if (Object.keys(erroresCliente).length) return;

    setEnviando(true);
    try {
      await onGuardar({
        fecha: datos.fecha,
        animo: datos.animo,
        ansiedad: datos.ansiedad,
        estres: datos.estres,
        nota: datos.nota.trim() || null,
      });
      setDatos({ fecha: hoyISO(), animo: 5, ansiedad: 5, estres: 5, nota: "" });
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
      <h2 className="mc-title-2">¿Cómo te sientes hoy?</h2>
      <p className="mc-subtitle">Mueve cada deslizador de 0 (nada) a 10 (muchísimo).</p>
      <Alerta>{errorGeneral}</Alerta>

      <Campo id="eval-fecha" etiqueta="Fecha" error={errores.fecha}>
        <input
          id="eval-fecha"
          type="date"
          max={hoyISO()}
          className={`mc-input${errores.fecha ? " is-invalid" : ""}`}
          value={datos.fecha}
          onChange={(e) => setDatos({ ...datos, fecha: e.target.value })}
        />
      </Campo>

      {DESLIZADORES.map(({ campo, texto }) => (
        <Campo key={campo} id={`eval-${campo}`} etiqueta={texto} error={errores[campo]}>
          <div className="mc-deslizador">
            <input
              id={`eval-${campo}`}
              type="range"
              min="0"
              max="10"
              step="1"
              value={datos[campo]}
              onChange={(e) => setDatos({ ...datos, [campo]: Number(e.target.value) })}
            />
            <output className="mc-valor" htmlFor={`eval-${campo}`}>{datos[campo]}</output>
          </div>
        </Campo>
      ))}

      <Campo id="eval-nota" etiqueta="Nota (opcional)" error={errores.nota}>
        <textarea
          id="eval-nota"
          rows={3}
          maxLength={1000}
          className={`mc-input${errores.nota ? " is-invalid" : ""}`}
          value={datos.nota}
          onChange={(e) => setDatos({ ...datos, nota: e.target.value })}
          placeholder="¿Algo que quieras recordar de hoy?"
        />
      </Campo>

      <button type="submit" className="btn-mc" disabled={enviando}>
        {enviando ? "Guardando..." : "Guardar evaluación"}
      </button>
    </form>
  );
}

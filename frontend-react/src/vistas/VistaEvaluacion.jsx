/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Vista: VistaEvaluacion
 *
 * Qué hace: formulario de evaluación diaria y, debajo, el historial completo.
 * Tras guardar, recarga el historial y avisa el resultado.
 * Props: ninguna.
 * Por qué existe: reúne el registro y la consulta de evaluaciones en una pantalla.
 */
import { useCallback, useEffect, useState } from "react";
import Alerta from "../components/Alerta.jsx";
import Cargando from "../components/Cargando.jsx";
import FormularioEvaluacion from "../components/FormularioEvaluacion.jsx";
import HistorialEvaluaciones from "../components/HistorialEvaluaciones.jsx";
import { api } from "../services/api.js";

export default function VistaEvaluacion() {
  const [evaluaciones, setEvaluaciones] = useState(null);
  const [error, setError] = useState("");
  const [exito, setExito] = useState("");

  // Recarga la lista desde la API (se usa después de guardar o eliminar)
  const cargar = useCallback(async () => {
    try {
      const datos = await api.listarEvaluaciones();
      setEvaluaciones(datos.evaluaciones);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  // Carga inicial al abrir la vista
  useEffect(() => {
    let activo = true;
    api
      .listarEvaluaciones()
      .then((datos) => activo && setEvaluaciones(datos.evaluaciones))
      .catch((e) => activo && setError(e.message));
    return () => {
      activo = false;
    };
  }, []);

  async function guardar(datos) {
    setExito("");
    const respuesta = await api.crearEvaluacion(datos);
    setExito(respuesta.mensaje);
    await cargar();
  }

  return (
    <div className="mc-seccion">
      <h1 className="mc-title">Evaluación diaria</h1>
      <Alerta tipo="exito" onCerrar={() => setExito("")}>{exito}</Alerta>
      <FormularioEvaluacion onGuardar={guardar} />
      <section className="mc-card">
        <h2 className="mc-title-2">Historial</h2>
        {error && <Alerta>{error}</Alerta>}
        {!evaluaciones && !error ? <Cargando /> : evaluaciones && <HistorialEvaluaciones evaluaciones={evaluaciones} />}
      </section>
    </div>
  );
}

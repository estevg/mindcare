/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Vista: Panel
 *
 * Qué hace: pantalla de inicio con el resumen de promedios, las últimas
 * evaluaciones y las recomendaciones más recientes.
 * Props:
 *  - usuario: persona con sesión (para el saludo).
 *  - onIr(clave): cambia de pestaña.
 * Por qué existe: es la vista que junta lo más útil de las demás secciones.
 */
import { useEffect, useState } from "react";
import Alerta from "../components/Alerta.jsx";
import Cargando from "../components/Cargando.jsx";
import HistorialEvaluaciones from "../components/HistorialEvaluaciones.jsx";
import ListaRecomendaciones from "../components/ListaRecomendaciones.jsx";
import TarjetaResumen from "../components/TarjetaResumen.jsx";
import { api } from "../services/api.js";

export default function Panel({ usuario, onIr }) {
  const [evaluaciones, setEvaluaciones] = useState(null);
  const [recomendaciones, setRecomendaciones] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let activo = true;
    Promise.all([api.listarEvaluaciones(), api.listarRecomendaciones()])
      .then(([ev, rec]) => {
        if (!activo) return;
        setEvaluaciones(ev.evaluaciones);
        setRecomendaciones(rec.recomendaciones);
      })
      .catch((e) => activo && setError(e.message));
    return () => {
      activo = false;
    };
  }, []);

  if (error) return <Alerta>{error}</Alerta>;
  if (!evaluaciones) return <Cargando texto="Cargando tu panel..." />;

  return (
    <div className="mc-seccion">
      <h1 className="mc-title">Hola, {usuario.nombres}</h1>
      <TarjetaResumen evaluaciones={evaluaciones} />

      <section className="mc-card">
        <div className="mc-seccion-cabecera">
          <h2 className="mc-title-2">Últimas evaluaciones</h2>
          <button type="button" className="btn-mc-soft btn-pequeno" onClick={() => onIr("evaluacion")}>
            Registrar
          </button>
        </div>
        <HistorialEvaluaciones evaluaciones={evaluaciones} limite={5} />
      </section>

      <section>
        <div className="mc-seccion-cabecera">
          <h2 className="mc-title-2">Recomendaciones recientes</h2>
          <button type="button" className="btn-mc-soft btn-pequeno" onClick={() => onIr("recomendaciones")}>
            Ver todas
          </button>
        </div>
        <ListaRecomendaciones recomendaciones={recomendaciones} limite={2} />
      </section>
    </div>
  );
}

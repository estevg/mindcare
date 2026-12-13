/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Vista: VistaRecomendaciones
 *
 * Qué hace: carga y muestra todas las recomendaciones del usuario.
 * Props: ninguna.
 * Por qué existe: separa la consulta de la API del componente que solo dibuja.
 */
import { useEffect, useState } from "react";
import Alerta from "../components/Alerta.jsx";
import Cargando from "../components/Cargando.jsx";
import ListaRecomendaciones from "../components/ListaRecomendaciones.jsx";
import { api } from "../services/api.js";

export default function VistaRecomendaciones() {
  const [recomendaciones, setRecomendaciones] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let activo = true;
    api
      .listarRecomendaciones()
      .then((datos) => activo && setRecomendaciones(datos.recomendaciones))
      .catch((e) => activo && setError(e.message));
    return () => {
      activo = false;
    };
  }, []);

  return (
    <div className="mc-seccion">
      <h1 className="mc-title">Recomendaciones</h1>
      <Alerta>{error}</Alerta>
      {recomendaciones ? <ListaRecomendaciones recomendaciones={recomendaciones} /> : !error && <Cargando />}
    </div>
  );
}

/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Vista: VistaActividades
 *
 * Qué hace: lista las actividades, las filtra por categoría con la API y
 * permite marcarlas como realizadas.
 * Props: ninguna.
 * Por qué existe: es la parte práctica de la app, donde la persona hace algo
 * para sentirse mejor y deja constancia.
 */
import { useEffect, useState } from "react";
import Alerta from "../components/Alerta.jsx";
import Cargando from "../components/Cargando.jsx";
import FiltroCategorias from "../components/FiltroCategorias.jsx";
import TarjetaActividad from "../components/TarjetaActividad.jsx";
import { api } from "../services/api.js";
import { CATEGORIAS } from "../utils/validaciones.js";

export default function VistaActividades() {
  const [actividades, setActividades] = useState(null);
  const [categoria, setCategoria] = useState("");
  const [realizadas, setRealizadas] = useState([]);
  const [error, setError] = useState("");
  const [exito, setExito] = useState("");

  useEffect(() => {
    let activo = true;
    api
      .listarActividades(categoria)
      .then((datos) => {
        if (!activo) return;
        setError("");
        setActividades(datos.actividades);
      })
      .catch((e) => activo && setError(e.message));
    return () => {
      activo = false;
    };
  }, [categoria]);

  function cambiarCategoria(nueva) {
    setActividades(null);
    setExito("");
    setCategoria(nueva);
  }

  async function marcar(id) {
    setError("");
    setExito("");
    try {
      const respuesta = await api.marcarRealizada(id);
      setRealizadas((previas) => [...previas, id]);
      setExito(respuesta.mensaje);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="mc-seccion">
      <h1 className="mc-title">Actividades</h1>
      <FiltroCategorias categorias={CATEGORIAS} seleccionada={categoria} onCambiar={cambiarCategoria} />
      <Alerta tipo="exito" onCerrar={() => setExito("")}>{exito}</Alerta>
      <Alerta onCerrar={() => setError("")}>{error}</Alerta>
      {!actividades ? (
        !error && <Cargando />
      ) : actividades.length === 0 ? (
        <p className="mc-vacio">No hay actividades en esta categoría.</p>
      ) : (
        <div className="mc-grid">
          {actividades.map((actividad) => (
            <TarjetaActividad
              key={actividad.id}
              actividad={actividad}
              realizada={realizadas.includes(actividad.id)}
              onMarcar={marcar}
            />
          ))}
        </div>
      )}
    </div>
  );
}

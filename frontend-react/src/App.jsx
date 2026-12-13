/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente raíz: App
 *
 * Qué hace: si no hay sesión muestra Acceso (login y registro); si la hay,
 * muestra el Encabezado, el MenuNavegacion y la vista de la pestaña activa.
 * La navegación se resuelve con un estado, sin librería de rutas.
 * Por qué existe: es el único lugar que decide qué pantalla se ve.
 */
import { useState } from "react";
import Encabezado from "./components/Encabezado.jsx";
import MenuNavegacion from "./components/MenuNavegacion.jsx";
import { useAuth } from "./hooks/useAuth.js";
import Acceso from "./vistas/Acceso.jsx";
import Panel from "./vistas/Panel.jsx";
import VistaActividades from "./vistas/VistaActividades.jsx";
import VistaDiario from "./vistas/VistaDiario.jsx";
import VistaEvaluacion from "./vistas/VistaEvaluacion.jsx";
import VistaRecomendaciones from "./vistas/VistaRecomendaciones.jsx";

export default function App() {
  const { usuario, cerrarSesion } = useAuth();
  const [pestana, setPestana] = useState("panel");

  if (!usuario) return <Acceso />;

  async function salir() {
    await cerrarSesion();
    setPestana("panel");
  }

  return (
    <>
      <Encabezado usuario={usuario} onCerrarSesion={salir} />
      <MenuNavegacion activa={pestana} onCambiar={setPestana} />
      <main className="mc-contenido">
        {pestana === "panel" && <Panel usuario={usuario} onIr={setPestana} />}
        {pestana === "evaluacion" && <VistaEvaluacion />}
        {pestana === "diario" && <VistaDiario />}
        {pestana === "actividades" && <VistaActividades />}
        {pestana === "recomendaciones" && <VistaRecomendaciones />}
      </main>
    </>
  );
}

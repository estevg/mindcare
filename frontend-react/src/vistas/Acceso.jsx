/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Vista: Acceso
 *
 * Qué hace: pantalla pública que alterna entre el formulario de login y el de
 * registro. Tras registrarse, vuelve al login con el correo ya escrito y un aviso.
 * Props: ninguna (usa useAuth).
 * Por qué existe: concentra la lógica de entrada para que App solo decida
 * entre "con sesión" y "sin sesión".
 */
import { useState } from "react";
import FormularioLogin from "../components/FormularioLogin.jsx";
import FormularioRegistro from "../components/FormularioRegistro.jsx";
import { useAuth } from "../hooks/useAuth.js";

export default function Acceso() {
  const { iniciarSesion, registrarse } = useAuth();
  const [modo, setModo] = useState("login");
  const [registrado, setRegistrado] = useState(null); // correo recién registrado

  async function registrar(datos) {
    await registrarse(datos);
    setRegistrado(datos.correo);
    setModo("login");
  }

  return (
    <main className="mc-acceso">
      <div className="mc-acceso-marca">
        <img src="/logo-mindcare.png" alt="" width="64" height="64" />
        <span className="mc-acceso-nombre">MindCare</span>
      </div>
      <div className="mc-card mc-acceso-tarjeta">
        {modo === "login" ? (
          <FormularioLogin
            correoInicial={registrado ?? ""}
            mensajeExito={registrado ? "Cuenta creada. Ya puedes iniciar sesión." : ""}
            onIngresar={iniciarSesion}
            onIrARegistro={() => setModo("registro")}
          />
        ) : (
          <FormularioRegistro onRegistrar={registrar} onIrALogin={() => setModo("login")} />
        )}
      </div>
    </main>
  );
}

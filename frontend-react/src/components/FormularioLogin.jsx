/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: FormularioLogin
 *
 * Qué hace: pide correo y contraseña, valida en el cliente y llama a la API.
 * Muestra el error general de la API ("Correo o contraseña incorrectos") y los
 * errores por campo si los hubiera.
 * Props:
 *  - correoInicial (opcional): correo con el que arranca el campo.
 *  - mensajeExito (opcional): aviso verde, por ejemplo tras registrarse.
 *  - onIngresar(correo, contrasena): promesa que inicia la sesión.
 *  - onIrARegistro: función para cambiar al formulario de registro.
 * Por qué existe: es la puerta de entrada; sin sesión no se ve nada más.
 */
import { useState } from "react";
import { ErrorApi } from "../services/api.js";
import { validarLogin } from "../utils/validaciones.js";
import Alerta from "./Alerta.jsx";
import Campo from "./Campo.jsx";

export default function FormularioLogin({ correoInicial = "", mensajeExito, onIngresar, onIrARegistro }) {
  const [datos, setDatos] = useState({ correo: correoInicial, contrasena: "" });
  const [errores, setErrores] = useState({});
  const [errorGeneral, setErrorGeneral] = useState("");
  const [enviando, setEnviando] = useState(false);

  const cambiar = (campo) => (evento) => setDatos({ ...datos, [campo]: evento.target.value });

  async function enviar(evento) {
    evento.preventDefault();
    setErrorGeneral("");
    const erroresCliente = validarLogin(datos);
    setErrores(erroresCliente);
    if (Object.keys(erroresCliente).length) return;

    setEnviando(true);
    try {
      await onIngresar(datos.correo.trim(), datos.contrasena);
    } catch (error) {
      if (error instanceof ErrorApi) {
        setErrores(error.errores);
        setErrorGeneral(Object.keys(error.errores).length ? "" : error.message);
      } else {
        setErrorGeneral("Ocurrió un error inesperado.");
      }
      setEnviando(false);
    }
  }

  return (
    <form className="mc-form" onSubmit={enviar} noValidate>
      <h1 className="mc-title">Inicia sesión</h1>
      <p className="mc-subtitle">Tu entrenador emocional diario.</p>
      <Alerta tipo="exito">{mensajeExito}</Alerta>
      <Alerta>{errorGeneral}</Alerta>

      <Campo id="login-correo" etiqueta="Correo" error={errores.correo}>
        <input
          id="login-correo"
          type="email"
          autoComplete="username"
          className={`mc-input${errores.correo ? " is-invalid" : ""}`}
          value={datos.correo}
          onChange={cambiar("correo")}
          placeholder="tucorreo@ejemplo.com"
        />
      </Campo>
      <Campo id="login-contrasena" etiqueta="Contraseña" error={errores.contrasena}>
        <input
          id="login-contrasena"
          type="password"
          autoComplete="current-password"
          className={`mc-input${errores.contrasena ? " is-invalid" : ""}`}
          value={datos.contrasena}
          onChange={cambiar("contrasena")}
        />
      </Campo>

      <button type="submit" className="btn-mc" disabled={enviando}>
        {enviando ? "Ingresando..." : "Ingresar"}
      </button>
      <p className="mc-enlace-fila">
        ¿No tienes cuenta?{" "}
        <button type="button" className="mc-enlace" onClick={onIrARegistro}>Regístrate</button>
      </p>
    </form>
  );
}

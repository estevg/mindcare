/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: FormularioRegistro
 *
 * Qué hace: crea una cuenta nueva. Valida en el cliente (obligatorios, cédula
 * de 6 a 15 dígitos, fecha no futura, contraseña de 8 o más) y muestra bajo cada
 * campo el error que devuelva la API, por ejemplo "Ya existe una cuenta con ese correo".
 * Props:
 *  - onRegistrar(datos): promesa que llama a la API; si sale bien, el
 *    componente padre lleva a la persona al login.
 *  - onIrALogin: función para volver al formulario de ingreso.
 * Por qué existe: permite crear usuarios nuevos sin salir de la aplicación.
 */
import { useState } from "react";
import { ErrorApi } from "../services/api.js";
import { hoyISO, validarRegistro } from "../utils/validaciones.js";
import Alerta from "./Alerta.jsx";
import Campo from "./Campo.jsx";

const VACIO = { nombres: "", apellidos: "", cedula: "", fecha_nacimiento: "", correo: "", contrasena: "" };

export default function FormularioRegistro({ onRegistrar, onIrALogin }) {
  const [datos, setDatos] = useState(VACIO);
  const [errores, setErrores] = useState({});
  const [errorGeneral, setErrorGeneral] = useState("");
  const [enviando, setEnviando] = useState(false);

  const cambiar = (campo) => (evento) => setDatos({ ...datos, [campo]: evento.target.value });
  const clase = (campo) => `mc-input${errores[campo] ? " is-invalid" : ""}`;

  async function enviar(evento) {
    evento.preventDefault();
    setErrorGeneral("");
    const erroresCliente = validarRegistro(datos);
    setErrores(erroresCliente);
    if (Object.keys(erroresCliente).length) return;

    setEnviando(true);
    try {
      await onRegistrar({
        ...datos,
        nombres: datos.nombres.trim(),
        apellidos: datos.apellidos.trim(),
        cedula: datos.cedula.trim(),
        correo: datos.correo.trim(),
      });
    } catch (error) {
      if (error instanceof ErrorApi) {
        setErrores(error.errores);
        setErrorGeneral(Object.keys(error.errores).length ? "Revisa los campos marcados." : error.message);
      } else {
        setErrorGeneral("Ocurrió un error inesperado.");
      }
      setEnviando(false);
    }
  }

  return (
    <form className="mc-form" onSubmit={enviar} noValidate>
      <h1 className="mc-title">Crea tu cuenta</h1>
      <p className="mc-subtitle">Empieza a registrar cómo te sientes.</p>
      <Alerta>{errorGeneral}</Alerta>

      <div className="mc-fila-2">
        <Campo id="reg-nombres" etiqueta="Nombres" error={errores.nombres}>
          <input id="reg-nombres" className={clase("nombres")} value={datos.nombres} onChange={cambiar("nombres")} maxLength={60} autoComplete="given-name" />
        </Campo>
        <Campo id="reg-apellidos" etiqueta="Apellidos" error={errores.apellidos}>
          <input id="reg-apellidos" className={clase("apellidos")} value={datos.apellidos} onChange={cambiar("apellidos")} maxLength={60} autoComplete="family-name" />
        </Campo>
      </div>
      <div className="mc-fila-2">
        <Campo id="reg-cedula" etiqueta="Cédula" error={errores.cedula}>
          <input id="reg-cedula" inputMode="numeric" className={clase("cedula")} value={datos.cedula} onChange={cambiar("cedula")} maxLength={15} />
        </Campo>
        <Campo id="reg-nacimiento" etiqueta="Fecha de nacimiento" error={errores.fecha_nacimiento}>
          <input id="reg-nacimiento" type="date" min="1900-01-01" max={hoyISO()} className={clase("fecha_nacimiento")} value={datos.fecha_nacimiento} onChange={cambiar("fecha_nacimiento")} />
        </Campo>
      </div>
      <Campo id="reg-correo" etiqueta="Correo" error={errores.correo}>
        <input id="reg-correo" type="email" className={clase("correo")} value={datos.correo} onChange={cambiar("correo")} autoComplete="email" />
      </Campo>
      <Campo id="reg-contrasena" etiqueta="Contraseña (mínimo 8 caracteres)" error={errores.contrasena}>
        <input id="reg-contrasena" type="password" className={clase("contrasena")} value={datos.contrasena} onChange={cambiar("contrasena")} autoComplete="new-password" />
      </Campo>

      <button type="submit" className="btn-mc" disabled={enviando}>
        {enviando ? "Creando cuenta..." : "Crear cuenta"}
      </button>
      <p className="mc-enlace-fila">
        ¿Ya tienes cuenta?{" "}
        <button type="button" className="mc-enlace" onClick={onIrALogin}>Inicia sesión</button>
      </p>
    </form>
  );
}

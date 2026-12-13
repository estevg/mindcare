/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Proveedor de autenticación.
 *
 * Qué hace: guarda el usuario de la sesión y ofrece iniciar sesión, registrarse
 * y cerrar sesión a todos los componentes mediante el hook useAuth.
 * Props: children (la aplicación).
 * Por qué existe: la sesión la necesitan muchos componentes y así no hay que
 * pasarla de padre a hijo ni usar librerías de estado externas.
 */
import { useCallback, useEffect, useMemo, useState } from "react";
import { ContextoAuth } from "./contexto-auth.js";
import {
  api,
  borrarSesion,
  guardarSesion,
  obtenerUsuarioGuardado,
  registrarAlExpirarSesion,
} from "../services/api.js";

export default function AuthProvider({ children }) {
  // El usuario se restaura desde localStorage si ya había una sesión
  const [usuario, setUsuario] = useState(() => obtenerUsuarioGuardado());

  // Si la API responde 401, se cierra la sesión local
  useEffect(() => {
    registrarAlExpirarSesion(() => setUsuario(null));
    return () => registrarAlExpirarSesion(null);
  }, []);

  const iniciarSesion = useCallback(async (correo, contrasena) => {
    const datos = await api.login(correo, contrasena);
    guardarSesion(datos.token, datos.usuario);
    setUsuario(datos.usuario);
  }, []);

  const registrarse = useCallback((datos) => api.registro(datos), []);

  const cerrarSesion = useCallback(async () => {
    try {
      await api.logout();
    } catch {
      // aunque falle la llamada, la sesión local se cierra igual
    }
    borrarSesion();
    setUsuario(null);
  }, []);

  const valor = useMemo(
    () => ({ usuario, iniciarSesion, registrarse, cerrarSesion }),
    [usuario, iniciarSesion, registrarse, cerrarSesion],
  );

  return <ContextoAuth.Provider value={valor}>{children}</ContextoAuth.Provider>;
}

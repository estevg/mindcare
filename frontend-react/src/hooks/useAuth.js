/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Hook useAuth: devuelve { usuario, iniciarSesion, registrarse, cerrarSesion }.
 * Solo funciona dentro de <AuthProvider>.
 */
import { useContext } from "react";
import { ContextoAuth } from "../context/contexto-auth.js";

export function useAuth() {
  const contexto = useContext(ContextoAuth);
  if (!contexto) throw new Error("useAuth debe usarse dentro de <AuthProvider>.");
  return contexto;
}

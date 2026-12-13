/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Objeto de contexto de autenticación. Se separa del proveedor para que cada
 * archivo exporte una sola cosa (componente o valor) y React pueda refrescar
 * los módulos sin perder el estado.
 */
import { createContext } from "react";

export const ContextoAuth = createContext(null);

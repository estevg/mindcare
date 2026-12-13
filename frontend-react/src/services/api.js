/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Cliente de la API Django basado en fetch.
 *
 * Qué hace: centraliza todas las llamadas HTTP (login, registro, evaluaciones,
 * diario, actividades y recomendaciones), agrega el token a la cabecera
 * "Authorization: Token <token>" y convierte los errores del servidor en
 * objetos ErrorApi que los formularios saben mostrar.
 * Por qué existe: así ningún componente conoce rutas ni cabeceras; si la API
 * cambia, solo se modifica este archivo.
 */

// Dirección base: se puede cambiar con la variable VITE_API_URL (ver README)
const URL_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api").replace(/\/$/, "");

// Claves usadas en localStorage
const CLAVE_TOKEN = "mindcare_token";
const CLAVE_USUARIO = "mindcare_usuario";

/** Error de la API: guarda el código HTTP, el mensaje y los errores por campo. */
export class ErrorApi extends Error {
  constructor(mensaje, estado = 0, errores = {}) {
    super(mensaje);
    this.name = "ErrorApi";
    this.estado = estado;
    this.errores = errores; // formato {campo: "mensaje"} cuando la API responde 400
  }
}

// ---------- Manejo del token y del usuario en localStorage ----------

function leer(clave) {
  try {
    return window.localStorage.getItem(clave);
  } catch {
    return null; // el navegador puede bloquear localStorage
  }
}

function escribir(clave, valor) {
  try {
    if (valor === null) window.localStorage.removeItem(clave);
    else window.localStorage.setItem(clave, valor);
  } catch {
    // sin almacenamiento la sesión dura solo mientras la página siga abierta
  }
}

export const obtenerToken = () => leer(CLAVE_TOKEN);

export function guardarSesion(token, usuario) {
  escribir(CLAVE_TOKEN, token);
  escribir(CLAVE_USUARIO, JSON.stringify(usuario));
}

export function borrarSesion() {
  escribir(CLAVE_TOKEN, null);
  escribir(CLAVE_USUARIO, null);
}

export function obtenerUsuarioGuardado() {
  try {
    return obtenerToken() ? JSON.parse(leer(CLAVE_USUARIO)) : null;
  } catch {
    return null;
  }
}

// Función que el contexto de autenticación registra para enterarse
// cuando el servidor responde 401 con una sesión que ya no sirve.
let alExpirarSesion = null;
export function registrarAlExpirarSesion(funcion) {
  alExpirarSesion = funcion;
}

// ---------- Petición base ----------

async function solicitar(ruta, { metodo = "GET", cuerpo, conToken = true } = {}) {
  const cabeceras = { Accept: "application/json" };
  if (cuerpo !== undefined) cabeceras["Content-Type"] = "application/json";
  const token = obtenerToken();
  if (conToken && token) cabeceras.Authorization = `Token ${token}`;

  let respuesta;
  try {
    respuesta = await fetch(`${URL_BASE}${ruta}`, {
      method: metodo,
      headers: cabeceras,
      body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
    });
  } catch {
    throw new ErrorApi("No se pudo conectar con el servidor. Revisa que la API esté en marcha.");
  }

  const datos = await respuesta.json().catch(() => ({}));

  if (!respuesta.ok) {
    // Token vencido o inválido: se cierra la sesión local
    if (respuesta.status === 401 && conToken && token) {
      borrarSesion();
      if (alExpirarSesion) alExpirarSesion();
    }
    throw new ErrorApi(
      datos.error || "No se pudo completar la solicitud.",
      respuesta.status,
      datos.errores || {},
    );
  }
  return datos;
}

// ---------- Servicios por recurso ----------

export const api = {
  // Autenticación
  login: (correo, contrasena) =>
    solicitar("/login", { metodo: "POST", cuerpo: { correo, contrasena }, conToken: false }),
  registro: (datos) => solicitar("/registro", { metodo: "POST", cuerpo: datos, conToken: false }),
  logout: () => solicitar("/logout", { metodo: "POST" }),

  // Actividades (filtro opcional por categoría)
  listarActividades: (categoria) =>
    solicitar(`/actividades${categoria ? `?categoria=${encodeURIComponent(categoria)}` : ""}`),
  marcarRealizada: (id) => solicitar(`/actividades/${id}/realizada`, { metodo: "POST", cuerpo: {} }),

  // Evaluaciones
  listarEvaluaciones: () => solicitar("/evaluaciones"),
  crearEvaluacion: (datos) => solicitar("/evaluaciones", { metodo: "POST", cuerpo: datos }),
  eliminarEvaluacion: (id) => solicitar(`/evaluaciones/${id}`, { metodo: "DELETE" }),

  // Diario emocional
  listarDiario: () => solicitar("/diario"),
  crearEntrada: (datos) => solicitar("/diario", { metodo: "POST", cuerpo: datos }),
  actualizarEntrada: (id, datos) => solicitar(`/diario/${id}`, { metodo: "PUT", cuerpo: datos }),
  eliminarEntrada: (id) => solicitar(`/diario/${id}`, { metodo: "DELETE" }),

  // Recomendaciones
  listarRecomendaciones: () => solicitar("/recomendaciones"),
};

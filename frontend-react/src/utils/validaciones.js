/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Validaciones del lado del cliente.
 *
 * Cada función recibe los datos de un formulario y devuelve un objeto
 * {campo: "mensaje"}; si está vacío, los datos son válidos. Las reglas
 * replican las de la API para avisar antes de enviar. El servidor sigue
 * siendo quien decide: sus errores también se muestran junto a cada campo.
 */

export const EMOCIONES = ["Feliz", "Tranquila", "Neutral", "Ansiosa", "Triste"];
export const CATEGORIAS = ["Respiración", "Mindfulness", "Journaling"];

/** Fecha de hoy en formato AAAA-MM-DD según la hora local del equipo. */
export function hoyISO() {
  const ahora = new Date();
  const mes = String(ahora.getMonth() + 1).padStart(2, "0");
  const dia = String(ahora.getDate()).padStart(2, "0");
  return `${ahora.getFullYear()}-${mes}-${dia}`;
}

// Comparar cadenas AAAA-MM-DD equivale a comparar fechas
const esFechaFutura = (fecha) => fecha > hoyISO();
const esFechaValida = (fecha) => /^\d{4}-\d{2}-\d{2}$/.test(fecha) && !Number.isNaN(Date.parse(fecha));

export function validarLogin({ correo, contrasena }) {
  const errores = {};
  if (!correo.trim()) errores.correo = "Escribe tu correo.";
  else if (!/^\S+@\S+\.\S+$/.test(correo.trim())) errores.correo = "Escribe un correo válido.";
  if (!contrasena) errores.contrasena = "Escribe tu contraseña.";
  return errores;
}

export function validarRegistro(datos) {
  const errores = {};
  if (!datos.nombres.trim()) errores.nombres = "Escribe tus nombres.";
  else if (datos.nombres.trim().length > 60) errores.nombres = "Máximo 60 caracteres.";

  if (!datos.apellidos.trim()) errores.apellidos = "Escribe tus apellidos.";
  else if (datos.apellidos.trim().length > 60) errores.apellidos = "Máximo 60 caracteres.";

  if (!datos.cedula.trim()) errores.cedula = "Escribe tu cédula.";
  else if (!/^\d{6,15}$/.test(datos.cedula.trim())) {
    errores.cedula = "La cédula debe tener entre 6 y 15 dígitos, sin puntos ni letras.";
  }

  if (!datos.fecha_nacimiento) errores.fecha_nacimiento = "Indica tu fecha de nacimiento.";
  else if (!esFechaValida(datos.fecha_nacimiento)) errores.fecha_nacimiento = "Fecha no válida.";
  else if (esFechaFutura(datos.fecha_nacimiento)) errores.fecha_nacimiento = "La fecha no puede ser futura.";
  else if (datos.fecha_nacimiento < "1900-01-01") errores.fecha_nacimiento = "La fecha debe ser desde 1900.";

  if (!datos.correo.trim()) errores.correo = "Escribe tu correo.";
  else if (!/^\S+@\S+\.\S+$/.test(datos.correo.trim())) errores.correo = "Escribe un correo válido.";

  if (!datos.contrasena) errores.contrasena = "Crea una contraseña.";
  else if (datos.contrasena.length < 8) errores.contrasena = "Mínimo 8 caracteres.";

  return errores;
}

export function validarEvaluacion({ fecha, animo, ansiedad, estres, nota }) {
  const errores = {};
  if (!fecha) errores.fecha = "Indica la fecha.";
  else if (!esFechaValida(fecha)) errores.fecha = "Fecha no válida.";
  else if (esFechaFutura(fecha)) errores.fecha = "La fecha no puede ser futura.";

  for (const [campo, valor] of Object.entries({ animo, ansiedad, estres })) {
    if (!Number.isInteger(valor) || valor < 0 || valor > 10) errores[campo] = "Debe ser un número de 0 a 10.";
  }
  if (nota.length > 1000) errores.nota = "Máximo 1000 caracteres.";
  return errores;
}

export function validarEntrada({ fecha, emocion, texto }) {
  const errores = {};
  if (!fecha) errores.fecha = "Indica la fecha.";
  else if (!esFechaValida(fecha)) errores.fecha = "Fecha no válida.";
  else if (esFechaFutura(fecha)) errores.fecha = "La fecha no puede ser futura.";

  if (!EMOCIONES.includes(emocion)) errores.emocion = "Elige cómo te sientes.";
  if (!texto.trim()) errores.texto = "Escribe tu entrada.";
  else if (texto.length > 2000) errores.texto = "Máximo 2000 caracteres.";
  return errores;
}

/** Convierte AAAA-MM-DD en una fecha legible, por ejemplo "13 dic 2026". */
export function formatearFecha(fecha) {
  const [anio, mes, dia] = fecha.split("-").map(Number);
  return new Date(anio, mes - 1, dia).toLocaleDateString("es-CO", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

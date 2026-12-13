"""Menú de consola del CRUD de evaluaciones.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

Solo se ocupa de pedir datos, mostrar resultados y llamar al DAO. Las
reglas de validación están en validaciones.py y el SQL en evaluacion_dao.py.
"""

import sys
from datetime import date

import evaluacion_dao as dao
import validaciones as val

OPCIONES = (
    "1. Registrar evaluación",
    "2. Listar evaluaciones",
    "3. Buscar por usuario o fecha",
    "4. Actualizar evaluación",
    "5. Eliminar evaluación",
    "6. Ver promedios por usuario",
    "0. Salir",
)


def leer(mensaje):
    """Lee una línea del teclado.

    Si la entrada viene por tubería (no es una terminal), la repite en
    pantalla para que la sesión quede legible en una captura.
    """
    texto = input(mensaje)
    if not sys.stdin.isatty():
        print(texto)
    return texto


def pedir(mensaje, validador, por_defecto=None):
    """Pide un dato hasta que el validador lo acepte.

    Si hay valor por defecto, una entrada vacía lo usa.
    """
    while True:
        texto = leer(mensaje)
        if not texto.strip() and por_defecto is not None:
            texto = por_defecto
        try:
            return validador(texto)
        except ValueError as error:
            print(f"  Dato no válido: {error}")


def mostrar_evaluaciones(filas):
    """Imprime una tabla de evaluaciones."""
    if not filas:
        print("  No hay evaluaciones para mostrar.")
        return
    print(
        f"  {'ID':<4}{'Usuario':<22}{'Fecha':<12}"
        f"{'Ánimo':<7}{'Ansied.':<9}{'Estrés':<8}Nota"
    )
    print("  " + "-" * 78)
    for f in filas:
        print(
            f"  {f['id_evaluacion']:<4}{f['usuario'][:20]:<22}"
            f"{f['fecha'].isoformat():<12}{f['animo']:<7}"
            f"{f['ansiedad']:<9}{f['estres']:<8}{f['nota'] or ''}"
        )


def _pedir_usuario(conexion):
    """Muestra los usuarios y pide uno que exista."""
    for u in dao.listar_usuarios(conexion):
        print(f"  {u['id_usuario']}. {u['nombre']}")

    def existente(texto):
        id_usuario = val.validar_id(texto, "El usuario")
        if not dao.usuario_existe(conexion, id_usuario):
            raise ValueError("El usuario indicado no existe.")
        return id_usuario

    return pedir("Id del usuario: ", existente)


def _pedir_valores(valores_actuales=None):
    """Pide ánimo, ansiedad, estrés y nota (con valores por defecto)."""
    act = valores_actuales or {}

    def pedir_escala(clave, etiqueta, sujeto):
        sufijo = f" [{act[clave]}]" if clave in act else ""
        defecto = str(act[clave]) if clave in act else None
        return pedir(
            f"{etiqueta} (0-10){sufijo}: ",
            lambda t: val.validar_escala(t, sujeto),
            defecto,
        )

    animo = pedir_escala("animo", "Ánimo", "El ánimo")
    ansiedad = pedir_escala("ansiedad", "Ansiedad", "La ansiedad")
    estres = pedir_escala("estres", "Estrés", "El estrés")
    nota_actual = act.get("nota")
    sufijo = " [Enter conserva]" if nota_actual else ""
    nota = pedir(
        f"Nota (opcional, máx. 500 caracteres){sufijo}: ",
        val.validar_nota,
        nota_actual,
    )
    return animo, ansiedad, estres, nota


def registrar(conexion):
    """Opción 1: registra una evaluación nueva."""
    print("\n--- Registrar evaluación ---")
    id_usuario = _pedir_usuario(conexion)
    hoy = date.today().isoformat()
    fecha = pedir(
        f"Fecha AAAA-MM-DD [{hoy}]: ", val.validar_fecha, por_defecto=hoy
    )
    animo, ansiedad, estres, nota = _pedir_valores()
    nuevo_id = dao.insertar(
        conexion, id_usuario, fecha, animo, ansiedad, estres, nota
    )
    print(f"  Evaluación registrada con id {nuevo_id}.")


def listar(conexion):
    """Opción 2: lista todas las evaluaciones."""
    print("\n--- Evaluaciones ---")
    mostrar_evaluaciones(dao.listar(conexion))


def buscar(conexion):
    """Opción 3: busca por usuario o por fecha."""
    print("\n--- Buscar evaluaciones ---")
    print("  1. Por usuario")
    print("  2. Por fecha")
    modo = leer("Elige 1 o 2: ").strip()
    if modo == "1":
        id_usuario = pedir(
            "Id del usuario: ", lambda t: val.validar_id(t, "El usuario")
        )
        mostrar_evaluaciones(dao.buscar_por_usuario(conexion, id_usuario))
    elif modo == "2":
        fecha = pedir("Fecha AAAA-MM-DD: ", val.validar_fecha)
        mostrar_evaluaciones(dao.buscar_por_fecha(conexion, fecha))
    else:
        print("  Opción no válida.")


def actualizar(conexion):
    """Opción 4: actualiza los valores de una evaluación."""
    print("\n--- Actualizar evaluación ---")
    id_eval = pedir(
        "Id de la evaluación: ", lambda t: val.validar_id(t, "El id")
    )
    actual = dao.obtener(conexion, id_eval)
    if actual is None:
        print("  No existe una evaluación con ese id.")
        return
    mostrar_evaluaciones([actual])
    print("  Enter conserva el valor entre corchetes.")
    animo, ansiedad, estres, nota = _pedir_valores(actual)
    dao.actualizar(conexion, id_eval, animo, ansiedad, estres, nota)
    print("  Evaluación actualizada.")


def eliminar(conexion):
    """Opción 5: elimina una evaluación tras confirmar."""
    print("\n--- Eliminar evaluación ---")
    id_eval = pedir(
        "Id de la evaluación: ", lambda t: val.validar_id(t, "El id")
    )
    actual = dao.obtener(conexion, id_eval)
    if actual is None:
        print("  No existe una evaluación con ese id.")
        return
    mostrar_evaluaciones([actual])
    respuesta = leer("¿Seguro que deseas eliminarla? (s/n): ")
    if respuesta.strip().lower() in ("s", "si", "sí"):
        dao.eliminar(conexion, id_eval)
        print("  Evaluación eliminada.")
    else:
        print("  Operación cancelada.")


def promedios(conexion):
    """Opción 6: muestra los promedios por usuario."""
    print("\n--- Promedios por usuario ---")
    filas = dao.promedios_por_usuario(conexion)
    if not filas:
        print("  No hay datos para calcular promedios.")
        return
    print(
        f"  {'Usuario':<22}{'Registros':<11}{'Ánimo':<8}"
        f"{'Ansied.':<9}Estrés"
    )
    print("  " + "-" * 58)
    for f in filas:
        print(
            f"  {f['usuario'][:20]:<22}{f['total']:<11}{f['animo']:<8}"
            f"{f['ansiedad']:<9}{f['estres']}"
        )


ACCIONES = {
    "1": registrar,
    "2": listar,
    "3": buscar,
    "4": actualizar,
    "5": eliminar,
    "6": promedios,
}


def ejecutar(conexion):
    """Bucle principal del menú. Termina con 0 o al acabar la entrada."""
    while True:
        print("\n=== MindCare · Evaluaciones diarias ===")
        for opcion in OPCIONES:
            print(opcion)
        try:
            eleccion = leer("Elige una opción: ").strip()
        except EOFError:
            print()
            break
        if eleccion == "0":
            break
        accion = ACCIONES.get(eleccion)
        if accion is None:
            print("  Opción no válida, elige un número del menú.")
            continue
        try:
            accion(conexion)
        except dao.ErrorDatos as error:
            print(f"  Error: {error}")
        except EOFError:
            print()
            break
    print("Hasta pronto.")

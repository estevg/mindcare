"""
MindCare - Pruebas funcionales con Selenium WebDriver (Python)
Autor: Esteban David Vega Iriarte - Ficha 3235908

Funciones de apoyo comunes a todos los casos: configuración, datos de prueba,
acceso a la base de datos, esperas y capturas de pantalla.
"""
import os
import random
import subprocess
from pathlib import Path

from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as condiciones
from selenium.webdriver.support.ui import WebDriverWait

RAIZ = Path(__file__).resolve().parent.parent
RONDA = int(os.environ.get("MINDCARE_RONDA", "1"))
# La ronda 1 guarda en capturas/; las siguientes en capturas/ronda-N/ para no pisarla.
CARPETA_CAPTURAS = RAIZ / "capturas" / (f"ronda-{RONDA}" if RONDA > 1 else "")
CARPETA_RESULTADOS = RAIZ / "resultados"

URL_BASE = os.environ.get("MINDCARE_URL", "http://127.0.0.1:8080/mindcare/")
CONTENEDOR_MYSQL = "mindcare-mysql"
ESPERA = 10  # segundos máximos de espera explícita

# Correo con dominio reservado para pruebas: sirve para limpiar al final.
DOMINIO_PRUEBA = "@prueba.mindcare.test"
PREFIJO_CORREO = "selenium."


def url(ruta: str = "") -> str:
    """Devuelve la URL completa de una página de MindCare."""
    return URL_BASE + ruta


def crear_datos_usuario() -> dict:
    """Genera los datos de un usuario de prueba único para esta ejecución."""
    sufijo = random.randint(100000, 999999)
    return {
        "nombres": "Prueba",
        "apellidos": "Automatizada Selenium",
        "cedula": f"9{random.randint(10000000, 99999999)}",
        "fecha_nacimiento": "1999-05-20",
        "correo": f"{PREFIJO_CORREO}{sufijo}{DOMINIO_PRUEBA}",
        "contrasena": "ClaveSegura123",
    }


# ---------------------------------------------------------------- base de datos

def sql(consulta: str) -> str:
    """Ejecuta una consulta en el MySQL del contenedor y devuelve la salida."""
    resultado = subprocess.run(
        ["docker", "exec", CONTENEDOR_MYSQL, "mysql", "-uroot", "-N", "-B",
         "--default-character-set=utf8mb4", "-e", consulta],
        capture_output=True, text=True, check=True,
    )
    return resultado.stdout.strip()


def total_usuarios() -> int:
    return int(sql("SELECT COUNT(*) FROM mindcare.usuario"))


def borrar_usuarios_de_prueba() -> int:
    """Borra los usuarios de prueba (el borrado en cascada limpia lo demás)."""
    patron = f"{PREFIJO_CORREO}%{DOMINIO_PRUEBA}"
    antes = total_usuarios()
    sql(f"DELETE FROM mindcare.usuario WHERE correo LIKE '{patron}'")
    return antes - total_usuarios()


# ------------------------------------------------------------------- navegador

def esperar_url(driver, fragmento: str):
    """Espera hasta que la URL actual contenga el fragmento."""
    WebDriverWait(driver, ESPERA).until(condiciones.url_contains(fragmento))


def esperar_texto(driver, texto: str):
    """Espera hasta que el texto sea visible en la página (equivale a assertText)."""
    ignorar = (StaleElementReferenceException, WebDriverException)
    WebDriverWait(driver, ESPERA, ignored_exceptions=ignorar).until(
        lambda d: texto in d.find_element(By.TAG_NAME, "body").text,
        message=f"No apareció el texto: {texto!r}",
    )


def texto_pagina(driver) -> str:
    return driver.find_element(By.TAG_NAME, "body").text


def escribir(driver, id_campo: str, valor: str):
    """Limpia un campo y escribe un valor."""
    campo = driver.find_element(By.ID, id_campo)
    campo.clear()
    campo.send_keys(valor)


def llenar_registro(driver, datos: dict):
    """Llena el formulario de registro con los datos indicados."""
    escribir(driver, "nombres", datos["nombres"])
    escribir(driver, "apellidos", datos["apellidos"])
    escribir(driver, "cedula", datos["cedula"])
    # El campo de fecha se asigna por JavaScript para no depender del idioma del navegador.
    driver.execute_script(
        "arguments[0].value = arguments[1];",
        driver.find_element(By.ID, "fecha_nacimiento"), datos["fecha_nacimiento"],
    )
    escribir(driver, "correo", datos["correo"])
    escribir(driver, "contrasena", datos["contrasena"])
    escribir(driver, "confirmar", datos.get("confirmar", datos["contrasena"]))


def enviar_formulario(driver, selector: str = "form button[type=submit]"):
    """Pulsa el botón de envío visible del formulario principal."""
    boton = driver.find_element(By.CSS_SELECTOR, selector)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
    boton.click()


def registrar(driver, datos: dict):
    """Registra una cuenta nueva desde la interfaz y espera la pantalla de login."""
    driver.get(url("registro.php"))
    llenar_registro(driver, datos)
    enviar_formulario(driver)
    esperar_url(driver, "login.php")


def iniciar_sesion(driver, correo: str, contrasena: str):
    """Rellena y envía el formulario de inicio de sesión."""
    driver.get(url("login.php"))
    escribir(driver, "correo", correo)
    escribir(driver, "contrasena", contrasena)
    enviar_formulario(driver)


def cerrar_sesion_si_hay(driver):
    driver.get(url("logout.php"))
    esperar_url(driver, "login.php")


def fijar_deslizador(driver, id_campo: str, valor: int):
    """Mueve un deslizador 0-10 y dispara el evento para actualizar el número visible."""
    driver.execute_script(
        "var c = arguments[0]; c.value = arguments[1];"
        "c.dispatchEvent(new Event('input', {bubbles: true}));",
        driver.find_element(By.ID, id_campo), str(valor),
    )


def capturar(driver, nombre: str) -> str:
    """Guarda una captura de la ventana del navegador y devuelve su ruta relativa."""
    CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_CAPTURAS / f"{nombre}.png"
    driver.save_screenshot(str(ruta))
    return str(ruta.relative_to(RAIZ))

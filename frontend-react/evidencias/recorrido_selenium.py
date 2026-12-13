"""
Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
Recorrido de prueba del módulo React contra la API Django real.

Uso (con la API en 127.0.0.1:8000 y `npm run dev` en 127.0.0.1:5173):
    uv run --with selenium python evidencias/recorrido_selenium.py

Guarda capturas en evidencias/capturas/ y al final borra lo que creó
(evaluación de hoy y entradas de diario de la prueba) usando la API.
"""
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "http://127.0.0.1:5173"
API = "http://127.0.0.1:8000/api"
CAPTURAS = Path(__file__).parent / "capturas"
CAPTURAS.mkdir(exist_ok=True)
CORREO, CLAVE = "demo@mindcare.com", "MindCare2026"
MARCA = "Prueba React MindCare"
resultados = []


def crear_driver(ancho, alto, movil=False):
    opciones = webdriver.ChromeOptions()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--hide-scrollbars")
    driver = webdriver.Chrome(options=opciones)
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
        "width": ancho, "height": alto, "deviceScaleFactor": 1, "mobile": movil})
    driver.implicitly_wait(0)
    return driver


def espera(driver, t=10):
    return WebDriverWait(driver, t)


def foto(driver, nombre, ancho, completa=True, movil=False):
    """Captura la página; con completa=True ajusta el alto al contenido."""
    if completa:
        alto = driver.execute_script("return Math.max(document.documentElement.scrollHeight, 700)")
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": ancho, "height": alto, "deviceScaleFactor": 1, "mobile": movil})
    driver.save_screenshot(str(CAPTURAS / f"{nombre}.png"))
    print("captura", nombre)


def paso(nombre, condicion):
    resultados.append((nombre, bool(condicion)))
    print(("OK   " if condicion else "FALLA"), nombre)


def pestana(driver, texto):
    driver.find_element(By.XPATH, f"//nav//button[normalize-space()='{texto}']").click()


def boton(driver, texto):
    return driver.find_element(By.XPATH, f"//button[normalize-space()='{texto}']")


def login(driver, correo, clave):
    for id_, valor in (("login-correo", correo), ("login-contrasena", clave)):
        campo = driver.find_element(By.ID, id_)
        campo.clear()
        campo.send_keys(valor)
    boton(driver, "Ingresar").click()


def texto_pagina(driver):
    return driver.find_element(By.TAG_NAME, "body").text


def llamar(ruta, metodo="GET", cuerpo=None, token=None):
    req = urllib.request.Request(f"{API}{ruta}", method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Token {token}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def limpiar():
    """Borra con la API lo creado por la prueba."""
    token = llamar("/login", "POST", {"correo": CORREO, "contrasena": CLAVE})["token"]
    hoy = date.today().isoformat()
    borradas = 0
    for e in llamar("/evaluaciones", token=token)["evaluaciones"]:
        if e["fecha"] == hoy and (e["nota"] or "").startswith(MARCA):
            llamar(f"/evaluaciones/{e['id']}", "DELETE", token=token)
            borradas += 1
    for d in llamar("/diario", token=token)["entradas"]:
        if d["texto"].startswith(MARCA):
            llamar(f"/diario/{d['id']}", "DELETE", token=token)
            borradas += 1
    llamar("/logout", "POST", token=token)
    print("registros borrados:", borradas)


def recorrido_escritorio():
    d = crear_driver(1366, 900)
    try:
        d.get(URL)
        espera(d).until(EC.presence_of_element_located((By.ID, "login-correo")))
        foto(d, "01-login", 1366)

        # 1. Login fallido: primero validación del cliente, luego error de la API
        boton(d, "Ingresar").click()
        espera(d).until(lambda x: "Escribe tu correo." in texto_pagina(x))
        paso("validación cliente en login", "Escribe tu contraseña." in texto_pagina(d))
        foto(d, "02-login-validacion-cliente", 1366)
        login(d, CORREO, "ClaveEquivocada1")
        espera(d).until(lambda x: "Correo o contraseña incorrectos" in texto_pagina(x))
        paso("login fallido muestra el error de la API", True)
        foto(d, "03-login-fallido-api", 1366)

        # Registro: errores del cliente
        boton(d, "Regístrate").click()
        espera(d).until(EC.presence_of_element_located((By.ID, "reg-cedula")))
        boton(d, "Crear cuenta").click()
        espera(d).until(lambda x: "Escribe tu cédula." in texto_pagina(x))
        paso("validación cliente en registro", "Crea una contraseña." in texto_pagina(d))
        # Registro: error de servidor por campo (correo ya existente)
        for id_, v in (("reg-nombres", "Ana"), ("reg-apellidos", "Prueba"), ("reg-cedula", "1234567"),
                       ("reg-nacimiento", "01012000"), ("reg-correo", CORREO), ("reg-contrasena", "Clave12345")):
            d.find_element(By.ID, id_).send_keys(v)
        boton(d, "Crear cuenta").click()
        espera(d).until(lambda x: "Ya existe una cuenta con ese correo." in texto_pagina(x))
        paso("registro muestra error del servidor junto al campo", True)
        foto(d, "04-registro-errores", 1366)
        boton(d, "Inicia sesión").click()
        espera(d).until(EC.presence_of_element_located((By.ID, "login-correo")))

        # 2. Login demo
        login(d, CORREO, CLAVE)
        espera(d).until(lambda x: "Últimas evaluaciones" in texto_pagina(x))
        paso("login demo lleva al panel", "Hola, Camila" in texto_pagina(d))
        foto(d, "05-panel", 1366)

        # 3. Evaluación
        pestana(d, "Evaluación")
        espera(d).until(EC.presence_of_element_located((By.ID, "eval-animo")))
        foto(d, "06-evaluacion-formulario", 1366)
        for campo, valor in (("animo", 7), ("ansiedad", 3), ("estres", 4)):
            d.execute_script(
                "const e=arguments[0];"
                "Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,arguments[1]);"
                "e.dispatchEvent(new Event('input',{bubbles:true}));",
                d.find_element(By.ID, f"eval-{campo}"), str(valor))
        d.find_element(By.ID, "eval-nota").send_keys(f"{MARCA}: evaluación de hoy")
        boton(d, "Guardar evaluación").click()
        espera(d).until(lambda x: "Evaluación registrada" in texto_pagina(x))
        paso("evaluación guardada", True)
        foto(d, "07-evaluacion-guardada", 1366)
        # segundo intento el mismo día: error de duplicado junto a la fecha
        boton(d, "Guardar evaluación").click()
        espera(d).until(lambda x: "Ya registraste una evaluación para esa fecha." in texto_pagina(x))
        paso("duplicado muestra error junto al campo fecha", True)
        foto(d, "08-evaluacion-duplicada", 1366)

        # 4. Diario: validación, crear, editar, eliminar
        pestana(d, "Diario")
        espera(d).until(EC.presence_of_element_located((By.ID, "diario-texto")))
        boton(d, "Guardar entrada").click()
        espera(d).until(lambda x: "Elige cómo te sientes." in texto_pagina(x))
        paso("validación cliente en diario", "Escribe tu entrada." in texto_pagina(d))
        foto(d, "09-diario-validacion", 1366)
        boton(d, "Tranquila").click()
        d.find_element(By.ID, "diario-texto").send_keys(f"{MARCA}: salí a caminar <b>tilde</b> y me sentí bien.")
        boton(d, "Guardar entrada").click()
        espera(d).until(lambda x: "Entrada creada" in texto_pagina(x))
        paso("entrada creada y texto escapado (no se interpreta HTML)",
             "<b>tilde</b>" in texto_pagina(d))
        foto(d, "10-diario-entrada-creada", 1366)

        d.find_element(By.XPATH, f"//li[contains(., '{MARCA}')]//button[normalize-space()='Editar']").click()
        espera(d).until(lambda x: "Editar entrada" in texto_pagina(x))
        foto(d, "11-diario-editando", 1366)
        area = d.find_element(By.ID, "diario-texto")
        area.clear()
        area.send_keys(f"{MARCA}: texto editado.")
        boton(d, "Feliz").click()
        boton(d, "Guardar cambios").click()
        espera(d).until(lambda x: "Entrada actualizada" in texto_pagina(x))
        paso("entrada editada", f"{MARCA}: texto editado." in texto_pagina(d))
        foto(d, "12-diario-editada", 1366)

        d.find_element(By.XPATH, f"//li[contains(., '{MARCA}')]//button[normalize-space()='Eliminar']").click()
        espera(d).until(EC.presence_of_element_located((By.CSS_SELECTOR, "[role=dialog]")))
        foto(d, "13-diario-modal-eliminar", 1366, completa=False)
        # Cancelar no borra
        d.find_element(By.XPATH, "//div[@role='dialog']//button[normalize-space()='Cancelar']").click()
        paso("cancelar en el modal no elimina", MARCA in texto_pagina(d))
        d.find_element(By.XPATH, f"//li[contains(., '{MARCA}')]//button[normalize-space()='Eliminar']").click()
        d.find_element(By.XPATH, "//div[@role='dialog']//button[normalize-space()='Eliminar']").click()
        espera(d).until(lambda x: "Entrada eliminada" in texto_pagina(x))
        paso("entrada eliminada con modal propio", f"{MARCA}: texto editado." not in texto_pagina(d))
        foto(d, "14-diario-eliminada", 1366)

        # 5. Actividades
        pestana(d, "Actividades")
        espera(d).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".mc-actividad")))
        total = len(d.find_elements(By.CSS_SELECTOR, ".mc-actividad"))
        foto(d, "15-actividades-todas", 1366)
        boton(d, "Mindfulness").click()
        espera(d).until(lambda x: len(x.find_elements(By.CSS_SELECTOR, ".mc-actividad")) != total
                        or "Mindfulness" in x.find_element(By.CSS_SELECTOR, ".mc-chip").text)
        espera(d).until(lambda x: all("MINDFULNESS" in c.text.upper()
                                      for c in x.find_elements(By.CSS_SELECTOR, ".mc-actividad .mc-chip")))
        paso(f"filtro Mindfulness ({total} -> {len(d.find_elements(By.CSS_SELECTOR, '.mc-actividad'))} actividades)", True)
        foto(d, "16-actividades-filtradas", 1366)
        d.find_element(By.XPATH, "(//button[normalize-space()='Marcar como realizada'])[1]").click()
        espera(d).until(lambda x: "Actividad marcada como realizada" in texto_pagina(x))
        paso("actividad marcada como realizada", len(d.find_elements(By.XPATH, "//button[normalize-space()='Realizada']")) == 1)
        foto(d, "17-actividad-realizada", 1366)

        # 6. Recomendaciones
        pestana(d, "Recomendaciones")
        espera(d).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".mc-recomendacion")))
        paso("recomendaciones listadas", len(d.find_elements(By.CSS_SELECTOR, ".mc-recomendacion")) >= 1)
        foto(d, "18-recomendaciones", 1366)

        # 7. Cerrar sesión
        boton(d, "Cerrar sesión").click()
        espera(d).until(EC.presence_of_element_located((By.ID, "login-correo")))
        paso("cerrar sesión vuelve al login", d.execute_script("return localStorage.getItem('mindcare_token')") is None)
        foto(d, "19-sesion-cerrada", 1366)
    finally:
        d.quit()


def recorrido_movil():
    d = crear_driver(390, 844, movil=True)
    try:
        d.get(URL)
        espera(d).until(EC.presence_of_element_located((By.ID, "login-correo")))
        foto(d, "20-movil-login", 390, movil=True)
        login(d, CORREO, CLAVE)
        espera(d).until(lambda x: "Últimas evaluaciones" in texto_pagina(x))
        foto(d, "21-movil-panel", 390, movil=True)
        ancho_ok = d.execute_script("return document.documentElement.scrollWidth <= 390")
        for clave, nombre, esperado in (("Evaluación", "22-movil-evaluacion", "eval-animo"),
                                        ("Diario", "23-movil-diario", "diario-texto")):
            pestana(d, clave)
            espera(d).until(EC.presence_of_element_located((By.ID, esperado)))
            foto(d, nombre, 390, movil=True)
            ancho_ok = ancho_ok and d.execute_script("return document.documentElement.scrollWidth <= 390")
        pestana(d, "Actividades")
        espera(d).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".mc-actividad")))
        foto(d, "24-movil-actividades", 390, movil=True)
        ancho_ok = ancho_ok and d.execute_script("return document.documentElement.scrollWidth <= 390")
        pestana(d, "Recomendaciones")
        espera(d).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".mc-recomendacion")))
        foto(d, "25-movil-recomendaciones", 390, movil=True)
        ancho_ok = ancho_ok and d.execute_script("return document.documentElement.scrollWidth <= 390")
        paso("celular 390 px sin desplazamiento horizontal de página", ancho_ok)
    finally:
        d.quit()


if __name__ == "__main__":
    try:
        recorrido_escritorio()
        recorrido_movil()
    finally:
        limpiar()
    fallos = [n for n, ok in resultados if not ok]
    print(f"\n{len(resultados) - len(fallos)}/{len(resultados)} comprobaciones correctas")
    sys.exit(1 if fallos else 0)

"""
MindCare - Pruebas funcionales con Selenium WebDriver (Python)
Autor: Esteban David Vega Iriarte - Ficha 3235908

Casos CP01 a CP15. Cada caso verifica texto visible o URL (equivalente a assertText
de Selenium IDE) y toma una captura de pantalla en el momento clave.
"""
import re

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as condiciones
from selenium.webdriver.support.ui import Select, WebDriverWait

from pruebas import ayudas
from pruebas.ayudas import (
    enviar_formulario,
    escribir,
    esperar_texto,
    esperar_url,
    texto_pagina,
    url,
)

# --------------------------------------------------------------------- RF01 registro


@pytest.mark.caso("CP01", "Registro exitoso", "RF01")
def test_cp01_registro_exitoso(driver, usuario, captura):
    driver.get(url("registro.php"))
    esperar_texto(driver, "Crea tu espacio")
    ayudas.llenar_registro(driver, usuario)
    enviar_formulario(driver)

    esperar_url(driver, "login.php")
    esperar_texto(driver, "Cuenta creada. Ya puedes iniciar sesión.")
    captura("CP01-registro-exitoso")
    usuario["registrado"] = True

    guardado = ayudas.sql(
        f"SELECT correo, LEFT(contrasena, 4) FROM mindcare.usuario "
        f"WHERE correo = '{usuario['correo']}'"
    )
    assert usuario["correo"] in guardado, "El usuario no quedó guardado en la base de datos"
    assert "$2y$" in guardado, "La contraseña no se guardó como hash"


@pytest.mark.caso("CP02", "Registro con datos invalidos muestra mensajes", "RF01")
def test_cp02_registro_invalido(driver, usuario, captura):
    driver.get(url("registro.php"))

    # 1) Todos los campos vacíos
    enviar_formulario(driver)
    esperar_texto(driver, "Este campo es obligatorio.")
    assert len(driver.find_elements(By.CSS_SELECTOR, ".invalid-feedback")) >= 6

    # 2) Correo mal escrito, cédula con letras y contraseñas distintas
    malos = dict(usuario, correo="correo-sin-arroba", cedula="12ab56",
                 contrasena="ClaveSegura123", confirmar="OtraClave456")
    driver.get(url("registro.php"))
    ayudas.llenar_registro(driver, malos)
    enviar_formulario(driver)
    esperar_texto(driver, "Escribe un correo válido, por ejemplo nombre@correo.com.")
    pagina = texto_pagina(driver)
    assert "Solo números, entre 6 y 15 dígitos." in pagina
    assert "Las contraseñas no coinciden." in pagina
    captura("CP02-registro-invalido")
    assert "registro.php" in driver.current_url, "No debe avanzar con datos inválidos"

    # 3) Contraseña corta
    corta = dict(usuario, contrasena="abc123", confirmar="abc123",
                 correo="otro.correo@prueba.mindcare.test")
    driver.get(url("registro.php"))
    ayudas.llenar_registro(driver, corta)
    enviar_formulario(driver)
    esperar_texto(driver, "Debe tener al menos 8 caracteres.")


@pytest.mark.caso("CP13", "Registro con correo repetido es rechazado por el servidor", "RF01")
def test_cp13_registro_correo_repetido(driver, usuario, sesion, captura):
    ayudas.cerrar_sesion_si_hay(driver)
    otro = dict(usuario, cedula="9" + usuario["cedula"][1:][::-1])
    driver.get(url("registro.php"))
    ayudas.llenar_registro(driver, otro)
    enviar_formulario(driver)
    esperar_texto(driver, "Ya existe una cuenta con ese correo.")
    captura("CP13-registro-correo-repetido")
    assert "registro.php" in driver.current_url


# ---------------------------------------------------------------- RF02 inicio de sesión


@pytest.mark.caso("CP03", "Inicio de sesion correcto lleva al panel", "RF02")
def test_cp03_login_correcto(driver, usuario, captura):
    if not usuario["registrado"]:
        ayudas.registrar(driver, usuario)
        usuario["registrado"] = True
    ayudas.cerrar_sesion_si_hay(driver)
    ayudas.iniciar_sesion(driver, usuario["correo"], usuario["contrasena"])

    esperar_url(driver, "panel.php")
    esperar_texto(driver, f"Hola, {usuario['nombres']}. ¿Cómo te sientes hoy?")
    esperar_texto(driver, "Aún no registras hoy")
    captura("CP03-login-correcto")


@pytest.mark.caso("CP04", "Inicio de sesion con contrasena incorrecta muestra error", "RF02")
def test_cp04_login_clave_incorrecta(driver, usuario, captura):
    if not usuario["registrado"]:
        ayudas.registrar(driver, usuario)
        usuario["registrado"] = True
    ayudas.cerrar_sesion_si_hay(driver)
    ayudas.iniciar_sesion(driver, usuario["correo"], "ClaveEquivocada999")

    esperar_texto(driver, "Correo o contraseña incorrectos.")
    assert "login.php" in driver.current_url
    assert "panel.php" not in driver.current_url
    captura("CP04-login-clave-incorrecta")


@pytest.mark.caso("CP05", "Acceso al panel sin sesion redirige al login", "RF02")
def test_cp05_panel_sin_sesion(driver, captura):
    ayudas.cerrar_sesion_si_hay(driver)
    driver.get(url("panel.php"))

    esperar_url(driver, "login.php")
    esperar_texto(driver, "Inicia sesión para continuar.")
    captura("CP05-panel-sin-sesion")
    for pagina in ("evaluacion.php", "diario.php", "actividades.php", "perfil.php"):
        driver.get(url(pagina))
        esperar_url(driver, "login.php")


@pytest.mark.caso("CP12", "Cerrar sesion", "RF02")
def test_cp12_cerrar_sesion(driver, sesion, captura):
    driver.get(url("panel.php"))
    driver.find_element(By.XPATH, "//aside//a[contains(., 'Cerrar sesión')]").click()

    esperar_url(driver, "login.php")
    esperar_texto(driver, "Cerraste sesión. ¡Hasta pronto!")
    captura("CP12-cerrar-sesion")
    driver.get(url("panel.php"))
    esperar_url(driver, "login.php")
    assert "panel.php" not in driver.current_url, "La sesión debía estar cerrada"


# ------------------------------------------------------- RF03 evaluación y RF06 recomendaciones


@pytest.mark.caso("CP06", "Evaluacion diaria con ansiedad alta genera recomendacion", "RF03/RF06")
def test_cp06_evaluacion_ansiedad_alta(driver, sesion, captura):
    driver.get(url("evaluacion.php"))
    esperar_texto(driver, "Registra cómo te sientes hoy")
    ayudas.fijar_deslizador(driver, "animo", 6)
    ayudas.fijar_deslizador(driver, "ansiedad", 9)
    ayudas.fijar_deslizador(driver, "estres", 4)
    assert driver.find_element(By.ID, "valor_ansiedad").text == "9"
    escribir(driver, "nota", "Prueba automatizada de ansiedad alta.")
    enviar_formulario(driver)

    esperar_texto(driver, "Evaluación guardada. Revisa tus recomendaciones.")
    esperar_texto(driver, "Ya registraste tu evaluación de hoy.")
    captura("CP06-evaluacion-guardada")

    driver.get(url("recomendaciones.php"))
    esperar_texto(driver, "Respiración en caja")
    esperar_texto(driver, "Tu nivel de ansiedad está alto hoy; prueba una respiración en caja.")


def _id_usuario(correo: str) -> str:
    return ayudas.sql(f"SELECT id_usuario FROM mindcare.usuario WHERE correo = '{correo}'")


@pytest.mark.caso("CP07", "Evaluacion duplicada el mismo dia es rechazada", "RF03")
def test_cp07_evaluacion_duplicada(driver, sesion, captura):
    id_usuario = _id_usuario(sesion["correo"])
    # Estado inicial: sin evaluación hoy (la de CP06 se borra con SQL).
    ayudas.sql(f"DELETE FROM mindcare.evaluacion WHERE id_usuario = {id_usuario}")

    # Pestaña 1: abre el formulario y lo deja sin enviar.
    driver.get(url("evaluacion.php"))
    esperar_texto(driver, "Registra cómo te sientes hoy")
    pestana_1 = driver.current_window_handle

    # Pestaña 2: abre el mismo formulario y guarda la evaluación del día.
    driver.switch_to.new_window("tab")
    pestana_2 = driver.current_window_handle
    driver.get(url("evaluacion.php"))
    enviar_formulario(driver)
    esperar_texto(driver, "Evaluación guardada. Revisa tus recomendaciones.")
    driver.close()

    # Pestaña 1: intenta guardar otra evaluación el mismo día.
    driver.switch_to.window(pestana_1)
    assert pestana_2 != pestana_1
    enviar_formulario(driver)
    esperar_texto(driver, "Ya registraste tu evaluación de hoy. Podrás hacer otra mañana.")
    captura("CP07-evaluacion-duplicada")

    cantidad = ayudas.sql(
        f"SELECT COUNT(*) FROM mindcare.evaluacion WHERE id_usuario = {id_usuario}"
    )
    assert cantidad == "1", "Debe existir una sola evaluación por usuario y día"


# ------------------------------------------------------------------------- RF05 diario


def _elegir_emocion(driver, emocion: str):
    etiqueta = f"//label[@class='mc-pill'][normalize-space()='{emocion}']"
    driver.find_element(By.XPATH, etiqueta).click()


@pytest.mark.caso("CP08", "Diario: crear entrada", "RF05")
def test_cp08_diario_crear(driver, sesion, captura):
    driver.get(url("diario.php"))
    esperar_texto(driver, "Aún no has escrito nada.")
    _elegir_emocion(driver, "Tranquila")
    escribir(driver, "texto", "Entrada de prueba creada con Selenium.")
    enviar_formulario(driver)

    esperar_texto(driver, "Entrada guardada en tu diario.")
    esperar_texto(driver, "Entrada de prueba creada con Selenium.")
    assert "Tranquila" in texto_pagina(driver)
    captura("CP08-diario-crear")


@pytest.mark.caso("CP09", "Diario: editar entrada", "RF05")
def test_cp09_diario_editar(driver, sesion, captura):
    driver.get(url("diario.php"))
    esperar_texto(driver, "Entrada de prueba creada con Selenium.")
    driver.find_element(By.LINK_TEXT, "Editar").click()
    esperar_url(driver, "diario_editar.php")
    esperar_texto(driver, "Editar entrada")

    _elegir_emocion(driver, "Feliz")
    escribir(driver, "texto", "Entrada editada con Selenium.")
    enviar_formulario(driver)

    esperar_texto(driver, "Cambios guardados.")
    esperar_texto(driver, "Entrada editada con Selenium.")
    pagina = texto_pagina(driver)
    assert "Entrada de prueba creada con Selenium." not in pagina
    assert "Feliz" in pagina
    captura("CP09-diario-editar")


@pytest.mark.caso("CP10", "Diario: eliminar entrada con confirmacion", "RF05")
def test_cp10_diario_eliminar(driver, sesion, captura):
    driver.get(url("diario.php"))
    esperar_texto(driver, "Entrada editada con Selenium.")
    driver.find_element(By.XPATH, "//button[normalize-space()='Eliminar']").click()
    modal = driver.find_element(By.ID, "modalEliminar")
    WebDriverWait(driver, ayudas.ESPERA).until(condiciones.visibility_of(modal))
    esperar_texto(driver, "¿Eliminar esta entrada?")
    esperar_texto(driver, "Esta acción no se puede deshacer.")
    captura("CP10-diario-eliminar-confirmacion")

    # Primero se cancela: la entrada debe seguir ahí.
    cancelar = "//div[@id='modalEliminar']//button[normalize-space()='Cancelar']"
    driver.find_element(By.XPATH, cancelar).click()
    WebDriverWait(driver, ayudas.ESPERA).until(condiciones.invisibility_of_element(modal))
    assert "Entrada editada con Selenium." in texto_pagina(driver)

    # Ahora se confirma.
    driver.find_element(By.XPATH, "//button[normalize-space()='Eliminar']").click()
    WebDriverWait(driver, ayudas.ESPERA).until(condiciones.visibility_of(modal))
    driver.find_element(By.XPATH, "//button[normalize-space()='Sí, eliminar']").click()
    esperar_texto(driver, "Entrada eliminada.")
    assert "Entrada editada con Selenium." not in texto_pagina(driver)
    esperar_texto(driver, "Aún no has escrito nada.")
    captura("CP10-diario-eliminar")


# --------------------------------------------------------------------- RF04 actividades


@pytest.mark.caso("CP11", "Filtro de actividades por categoria", "RF04")
def test_cp11_filtro_actividades(driver, sesion, captura):
    driver.get(url("actividades.php"))
    esperar_texto(driver, "Elige algo para ti hoy")
    total = len(driver.find_elements(By.CSS_SELECTOR, "h2.mb-0"))
    assert total == 6, f"El catálogo debería mostrar 6 actividades y muestra {total}"

    Select(driver.find_element(By.ID, "categoria")).select_by_visible_text("Mindfulness")
    enviar_formulario(driver, "form[method=get] button[type=submit]")
    esperar_url(driver, "categoria=Mindfulness")

    titulos = [t.text for t in driver.find_elements(By.CSS_SELECTOR, "h2.mb-0")]
    assert sorted(titulos) == ["Atención al presente", "Escaneo corporal"], titulos
    categorias = {c.get_attribute("textContent").strip()
                  for c in driver.find_elements(By.CSS_SELECTOR, ".mc-chip")}
    assert categorias == {"Mindfulness"}
    captura("CP11-filtro-actividades")

    driver.find_element(By.LINK_TEXT, "Quitar filtros").click()
    esperar_texto(driver, "Respiración 4-7-8")


@pytest.mark.caso("CP14", "Marcar una actividad como realizada", "RF04")
def test_cp14_marcar_actividad(driver, sesion, captura):
    driver.get(url("actividades.php"))
    boton = "(//button[normalize-space()='Marcar como realizada'])[1]"
    driver.find_element(By.XPATH, boton).click()
    esperar_texto(driver, "¡Bien hecho! Marcaste «")
    esperar_texto(driver, "Realizada 1 vez")
    esperar_texto(driver, "Realizadas recientemente")
    captura("CP14-actividad-realizada")


# ----------------------------------------------------------------- RF07 perfil y progreso


@pytest.mark.caso("CP15", "Perfil: actualizar datos y ver el progreso en el panel", "RF07")
def test_cp15_perfil_y_panel(driver, sesion, captura):
    driver.get(url("perfil.php"))
    esperar_texto(driver, "Tus datos")
    assert driver.find_element(By.ID, "cedula").get_attribute("value") == sesion["cedula"]
    escribir(driver, "nombres", "Prueba Editada")
    driver.find_element(By.CSS_SELECTOR, "form input[name=accion][value=datos]") \
        .find_element(By.XPATH, "..").find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    esperar_texto(driver, "Datos actualizados.")
    captura("CP15-perfil-actualizado")

    driver.get(url("panel.php"))
    esperar_texto(driver, "Hola, Prueba Editada.")
    assert re.search(r"Evaluaciones", texto_pagina(driver))
    assert re.search(r"Actividades hechas", texto_pagina(driver))

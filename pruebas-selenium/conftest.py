"""
MindCare - Pruebas funcionales con Selenium WebDriver (Python)
Autor: Esteban David Vega Iriarte - Ficha 3235908

Configuración de pytest: navegador, usuario de prueba, limpieza de la base de datos
y generación de los resultados de cada ronda (JSON, TXT y consola).
"""
import json
from datetime import datetime

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pruebas import ayudas

RESULTADOS = []          # un diccionario por caso ejecutado
ESTADO = {"usuarios_antes": None, "borrados": None, "inicio": None}


def pytest_configure(config):
    config.addinivalue_line("markers", "caso(id, nombre, requisito): identifica el caso de prueba")
    ayudas.CARPETA_RESULTADOS.mkdir(exist_ok=True)


def pytest_sessionstart(session):
    ESTADO["inicio"] = datetime.now()
    ESTADO["usuarios_antes"] = ayudas.total_usuarios()


@pytest.fixture(scope="session")
def driver():
    """Chrome visible (sin modo headless) en una ventana de 1280x800."""
    opciones = Options()
    opciones.add_argument("--window-size=1280,800")
    opciones.add_argument("--disable-search-engine-choice-screen")
    opciones.add_argument("--no-first-run")
    opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
    opciones.add_experimental_option(
        "prefs", {"credentials_enable_service": False, "profile.password_manager_enabled": False}
    )
    navegador = webdriver.Chrome(options=opciones)
    navegador.set_window_size(1280, 800)
    navegador.implicitly_wait(0)
    yield navegador
    navegador.quit()


@pytest.fixture(scope="session")
def usuario():
    """Datos del usuario de prueba compartido por todos los casos (se crea en CP01)."""
    datos = ayudas.crear_datos_usuario()
    datos["registrado"] = False
    return datos


@pytest.fixture
def sesion(driver, usuario):
    """Deja al navegador con la sesión del usuario de prueba iniciada."""
    if not usuario["registrado"]:
        ayudas.registrar(driver, usuario)
        usuario["registrado"] = True
    ayudas.cerrar_sesion_si_hay(driver)
    ayudas.iniciar_sesion(driver, usuario["correo"], usuario["contrasena"])
    ayudas.esperar_url(driver, "panel.php")
    return usuario


@pytest.fixture(scope="session", autouse=True)
def limpieza_final():
    """Al terminar, borra los usuarios de prueba y comprueba que la base quedó igual."""
    yield
    ESTADO["borrados"] = ayudas.borrar_usuarios_de_prueba()


@pytest.fixture
def captura(request, driver):
    """Devuelve una función que toma la captura clave del caso y la anota en el resultado."""
    def tomar(nombre: str):
        request.node.captura = ayudas.capturar(driver, nombre)
    return tomar


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    informe = yield
    reporte = informe.get_result()
    if reporte.when != "call":
        return
    marca = item.get_closest_marker("caso")
    if marca is None:
        return
    id_caso, nombre, requisito = marca.args
    mensaje = ""
    captura = getattr(item, "captura", "")
    if reporte.failed:
        mensaje = str(call.excinfo.value).strip().splitlines()[0] if call.excinfo else "falló"
        navegador = item.funcargs.get("driver")
        if navegador is not None:
            try:
                captura = ayudas.capturar(navegador, f"{id_caso}-FALLO")
            except Exception:  # noqa: BLE001 - la captura nunca debe ocultar el fallo real
                pass
    RESULTADOS.append({
        "id": id_caso,
        "nombre": nombre,
        "requisito": requisito,
        "resultado": "APROBADO" if reporte.passed else "FALLIDO",
        "duracion_s": round(reporte.duration, 2),
        "mensaje": mensaje or "Todas las aserciones se cumplieron.",
        "captura": captura,
    })


def pytest_sessionfinish(session, exitstatus):
    """Escribe resultados/ronda-N.json y resultados/ronda-N.txt."""
    if not RESULTADOS:
        return
    ronda = ayudas.RONDA
    fin = datetime.now()
    total = len(RESULTADOS)
    aprobados = sum(1 for r in RESULTADOS if r["resultado"] == "APROBADO")
    resumen = {
        "proyecto": "MindCare",
        "autor": "Esteban David Vega Iriarte",
        "ficha": "3235908",
        "herramienta": "Selenium WebDriver (Python) + pytest",
        "ronda": ronda,
        "inicio": ESTADO["inicio"].strftime("%Y-%m-%d %H:%M:%S"),
        "fin": fin.strftime("%Y-%m-%d %H:%M:%S"),
        "duracion_total_s": round((fin - ESTADO["inicio"]).total_seconds(), 2),
        "total": total,
        "aprobados": aprobados,
        "fallidos": total - aprobados,
        "porcentaje_exito": round(100 * aprobados / total, 1),
        "usuarios_en_bd_antes": ESTADO["usuarios_antes"],
        "usuarios_de_prueba_borrados": ESTADO["borrados"],
        "casos": sorted(RESULTADOS, key=lambda r: r["id"]),
    }
    carpeta = ayudas.CARPETA_RESULTADOS
    (carpeta / f"ronda-{ronda}.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lineas = [
        "MindCare - Reporte de pruebas funcionales (Selenium WebDriver con Python)",
        "Autor: Esteban David Vega Iriarte - Ficha 3235908",
        f"Ronda {ronda}: {resumen['inicio']} a {resumen['fin']}"
        f" ({resumen['duracion_total_s']} s)",
        "",
        f"Total: {total}   Aprobados: {aprobados}   Fallidos: {total - aprobados}"
        f"   Exito: {resumen['porcentaje_exito']} %",
        "",
        f"{'ID':<6}{'Requisito':<11}{'Caso':<52}{'Resultado':<11}{'Dur. (s)':>9}",
        "-" * 89,
    ]
    for r in resumen["casos"]:
        lineas.append(
            f"{r['id']:<6}{r['requisito']:<11}{r['nombre']:<52}{r['resultado']:<11}"
            f"{r['duracion_s']:>9}"
        )
    lineas += ["", "Detalle:"]
    for r in resumen["casos"]:
        lineas.append(f"- {r['id']} [{r['resultado']}] {r['mensaje']}")
        if r["captura"]:
            lineas.append(f"    captura: {r['captura']}")
    lineas += [
        "",
        f"Usuarios en la base antes de la ronda: {ESTADO['usuarios_antes']}",
        f"Usuarios de prueba borrados al final: {ESTADO['borrados']}",
    ]
    (carpeta / f"ronda-{ronda}.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")

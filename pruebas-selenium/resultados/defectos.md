# MindCare - Registro de defectos

Proyecto: MindCare. Autor: Esteban David Vega Iriarte. Ficha 3235908.
Herramienta: Selenium WebDriver (Python) + pytest.

## Resumen

| ID | Caso | Severidad | Estado |
|----|------|-----------|--------|
| F01 | CP12 Cerrar sesión | Baja | Corregido y verificado en la ronda 2 |

## F01. Al cerrar sesión no se muestra el mensaje de despedida

- **Caso que lo detectó:** CP12 (Cerrar sesión), requisito RF02. Ronda 1.
- **Severidad:** baja. La sesión sí se cierra; solo se pierde el aviso al usuario.
- **Captura:** `capturas/F01-cerrar-sesion-sin-mensaje.png`

**Pasos**
1. Iniciar sesión con una cuenta válida.
2. Pulsar "Cerrar sesión" en el menú lateral.
3. Observar la pantalla de inicio de sesión.

**Esperado:** la pantalla de login muestra "Cerraste sesión. ¡Hasta pronto!"
(`logout.php` guarda ese mensaje con `mensaje_flash`).

**Obtenido:** se llega a `login.php` sin ningún mensaje (ver captura). La prueba
falló con `No apareció el texto: 'Cerraste sesión. ¡Hasta pronto!'`.

**Causa:** en `logout.php`, tras `session_destroy()` y borrar la cookie, el
`session_start()` siguiente reutiliza el identificador que el navegador aún envía
en la petición. PHP no emite una cookie nueva, el navegador queda sin cookie de
sesión y el mensaje queda guardado en una sesión que nunca se vuelve a leer.
Se comprobó también con `curl`: la respuesta solo trae `PHPSESSID=deleted`.

**Corrección** (archivo `web/logout.php`):

```diff
--- a/web/logout.php
+++ b/web/logout.php
@@ -9,6 +9,7 @@
 }
 session_destroy();
 
-session_start();   // sesión nueva y vacía solo para llevar el mensaje
+session_id(session_create_id());   // id nuevo: si no, PHP reutiliza el de la cookie borrada
+session_start();                   // sesión nueva y vacía solo para llevar el mensaje
 mensaje_flash('ok', 'Cerraste sesión. ¡Hasta pronto!');
 redirigir('login.php');
```

**Verificación:** en la ronda 2, CP12 pasa a APROBADO
(`capturas/ronda-2/CP12-cerrar-sesion.png`) y los otros 14 casos siguen aprobados.

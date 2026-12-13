<?php
/* Cerrar sesión: borra los datos de sesión y vuelve al inicio de sesión. */
require_once __DIR__ . '/includes/funciones.php';

$_SESSION = [];
if (ini_get('session.use_cookies')) {
    $p = session_get_cookie_params();
    setcookie(session_name(), '', time() - 3600, $p['path'], $p['domain'], $p['secure'], $p['httponly']);
}
session_destroy();

session_id(session_create_id());   // id nuevo: si no, PHP reutiliza el de la cookie borrada
session_start();                   // sesión nueva y vacía solo para llevar el mensaje
mensaje_flash('ok', 'Cerraste sesión. ¡Hasta pronto!');
redirigir('login.php');

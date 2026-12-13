<?php
/*
 * MindCare · Funciones comunes: sesión, mensajes, seguridad y utilidades.
 * Cada página la incluye con:  require_once __DIR__ . '/includes/funciones.php';
 */

require_once __DIR__ . '/../config/conexion.php';   // crea la variable $pdo

date_default_timezone_set('America/Bogota');

// Cookie de sesión solo accesible desde el servidor (no desde JavaScript).
session_set_cookie_params(['httponly' => true, 'samesite' => 'Lax']);
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

/** Escapa texto antes de imprimirlo en HTML (evita XSS). */
function e($texto): string
{
    return htmlspecialchars((string) $texto, ENT_QUOTES, 'UTF-8');
}

/** Redirige a otra página y termina el script. */
function redirigir(string $url): void
{
    header('Location: ' . $url);
    exit;
}

/** Devuelve true si hay un usuario con sesión iniciada. */
function hay_sesion(): bool
{
    return !empty($_SESSION['id_usuario']);
}

/** Obliga a iniciar sesión: si no hay, manda al login. Devuelve el id del usuario. */
function exigir_sesion(): int
{
    if (!hay_sesion()) {
        mensaje_flash('error', 'Inicia sesión para continuar.');
        redirigir('login.php');
    }
    return (int) $_SESSION['id_usuario'];
}

/** Guarda un mensaje que se muestra una sola vez en la siguiente página. */
function mensaje_flash(string $tipo, string $texto): void
{
    $_SESSION['flash'] = ['tipo' => $tipo, 'texto' => $texto];
}

/** Imprime (y borra) el mensaje flash, con el estilo de la maqueta. */
function mostrar_flash(): void
{
    if (empty($_SESSION['flash'])) {
        return;
    }
    $flash = $_SESSION['flash'];
    unset($_SESSION['flash']);
    if ($flash['tipo'] === 'ok') {
        echo '<div class="mc-alert-ok mb-4" role="status"><span class="mc-ok-icon">&#10003;</span>'
           . e($flash['texto']) . '</div>';
    } else {
        echo '<div class="mc-alert mb-4" role="alert"><span class="mc-alert-icon">!</span>'
           . e($flash['texto']) . '</div>';
    }
}

/** Imprime una lista de errores de validación con el estilo de alerta. */
function mostrar_errores(array $errores): void
{
    foreach ($errores as $error) {
        echo '<div class="mc-alert mb-3" role="alert"><span class="mc-alert-icon">!</span>'
           . e($error) . '</div>';
    }
}

/* ---------- Protección CSRF: cada formulario POST lleva un token secreto ---------- */

function csrf_token(): string
{
    if (empty($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
    return $_SESSION['csrf'];
}

/** Campo oculto para poner dentro de cada formulario. */
function csrf_campo(): string
{
    return '<input type="hidden" name="csrf" value="' . e(csrf_token()) . '">';
}

/** Comprueba el token recibido; si no coincide, corta la petición. */
function csrf_validar(): void
{
    $recibido = $_POST['csrf'] ?? '';
    if (!is_string($recibido) || !hash_equals(csrf_token(), $recibido)) {
        http_response_code(400);
        exit('Solicitud no válida (token de seguridad incorrecto). Vuelve atrás y recarga la página.');
    }
}

/* ---------- Utilidades de formularios y fechas ---------- */

/** Valor enviado por POST ya limpio de espacios (para volver a llenar el formulario). */
function post(string $campo): string
{
    return trim((string) ($_POST[$campo] ?? ''));
}

/** Convierte "2026-12-13" en "13 dic". */
function fecha_corta(string $fecha): string
{
    $meses = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
    $t = strtotime($fecha);
    return date('j', $t) . ' ' . $meses[(int) date('n', $t) - 1];
}

/** "Domingo, 13 de diciembre" para el saludo del panel. */
function fecha_larga_hoy(): string
{
    $dias = ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado'];
    $meses = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
              'septiembre', 'octubre', 'noviembre', 'diciembre'];
    return $dias[(int) date('w')] . ', ' . date('j') . ' de ' . $meses[(int) date('n') - 1];
}

/** Estilo (color de texto y fondo) de la etiqueta de cada emoción, igual que la maqueta. */
function estilo_emocion(string $emocion): string
{
    $colores = [
        'Feliz'     => ['#b5822c', '#f7f0e2'],
        'Tranquila' => ['#5aa07f', '#e8f2ec'],
        'Neutral'   => ['#61707a', '#eef2f4'],
        'Ansiosa'   => ['#2f6d94', '#e7f0f5'],
        'Triste'    => ['#8a6fc0', '#efeaf7'],
    ];
    [$texto, $fondo] = $colores[$emocion] ?? ['#61707a', '#eef2f4'];
    return "color:$texto;background:$fondo;text-transform:none;";
}

/** Estilo de la etiqueta de cada categoría de actividad. */
function estilo_categoria(string $categoria): string
{
    $colores = [
        'Respiración' => ['#2f6d94', '#e7f0f5'],
        'Mindfulness' => ['#5aa07f', '#e8f2ec'],
        'Journaling'  => ['#b5822c', '#f7f0e2'],
    ];
    [$texto, $fondo] = $colores[$categoria] ?? ['#61707a', '#eef2f4'];
    return "color:$texto;background:$fondo;";
}

/** Las 5 emociones permitidas por la BD (CHECK de entrada_diario). */
const EMOCIONES = ['Feliz', 'Tranquila', 'Neutral', 'Ansiosa', 'Triste'];

/** Las 3 categorías permitidas por la BD (CHECK de actividad). */
const CATEGORIAS = ['Respiración', 'Mindfulness', 'Journaling'];

/**
 * Crea recomendaciones a partir de una evaluación (regla sencilla):
 *  - ansiedad alta  -> Respiración en caja
 *  - estrés alto    -> Escaneo corporal
 *  - ánimo bajo     -> Carta a mí mismo
 * No repite la misma actividad el mismo día.
 */
function generar_recomendaciones(PDO $pdo, int $idUsuario, int $animo, int $ansiedad, int $estres): void
{
    $reglas = [];
    if ($ansiedad >= 7) {
        $reglas[] = ['Respiración en caja', 'Tu nivel de ansiedad está alto hoy; prueba una respiración en caja.'];
    }
    if ($estres >= 7) {
        $reglas[] = ['Escaneo corporal', 'Tu estrés está alto hoy; un escaneo corporal ayuda a soltar la tensión.'];
    }
    if ($animo <= 3) {
        $reglas[] = ['Carta a mí mismo', 'Tu ánimo está bajo hoy; escribir una carta amable puede ayudarte.'];
    }

    $buscar = $pdo->prepare('SELECT id_actividad FROM actividad WHERE titulo = :titulo');
    $existe = $pdo->prepare('SELECT 1 FROM recomendacion
                             WHERE id_usuario = :u AND id_actividad = :a AND fecha = :f');
    $crear  = $pdo->prepare('INSERT INTO recomendacion (id_usuario, id_actividad, fecha, motivo)
                             VALUES (:u, :a, :f, :motivo)');
    $hoy = date('Y-m-d');

    foreach ($reglas as [$titulo, $motivo]) {
        $buscar->execute([':titulo' => $titulo]);
        $idActividad = $buscar->fetchColumn();
        if (!$idActividad) {
            continue;
        }
        $existe->execute([':u' => $idUsuario, ':a' => $idActividad, ':f' => $hoy]);
        if (!$existe->fetchColumn()) {
            $crear->execute([':u' => $idUsuario, ':a' => $idActividad, ':f' => $hoy, ':motivo' => $motivo]);
        }
    }
}

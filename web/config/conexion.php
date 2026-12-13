<?php
/*
 * MindCare · Conexión a la base de datos con PDO.
 *
 * XAMPP (Windows, caso normal): usa los valores por defecto de abajo
 *   servidor 127.0.0.1, puerto 3306, usuario root, contraseña vacía.
 *
 * Si tu XAMPP corre MySQL en el puerto 3307 (como en la clase), cambia
 * SOLO la línea del puerto:  $puerto = '3307';
 *
 * Docker (prueba en Mac): docker-compose.yml define las variables de entorno
 *   DB_HOST=host.docker.internal  (el MySQL queda en la máquina anfitriona)
 * y por eso aquí se leen con getenv(). En XAMPP no existen y se usan los
 * valores por defecto.
 */

$servidor  = getenv('DB_HOST') ?: '127.0.0.1';
$puerto    = getenv('DB_PORT') ?: '3306';   // <- cambiar a '3307' si hace falta
$baseDatos = getenv('DB_NAME') ?: 'mindcare';
$usuarioBD = getenv('DB_USER') ?: 'root';
$claveBD   = getenv('DB_PASS') !== false ? getenv('DB_PASS') : '';   // vacía en XAMPP

try {
    $pdo = new PDO(
        "mysql:host=$servidor;port=$puerto;dbname=$baseDatos;charset=utf8mb4",
        $usuarioBD,
        $claveBD,
        [
            PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,   // los errores lanzan excepción
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,         // filas como arreglo asociativo
            PDO::ATTR_EMULATE_PREPARES   => false,                    // consultas preparadas reales
        ]
    );
} catch (PDOException $e) {
    // No se muestra el detalle técnico al usuario; queda en el log de PHP.
    error_log('MindCare: no se pudo conectar a MySQL: ' . $e->getMessage());
    http_response_code(500);
    echo '<h1>No se pudo conectar con la base de datos</h1>'
       . '<p>Revisa que MySQL esté iniciado, que hayas importado <code>mindcare.sql</code> '
       . 'y los datos de <code>config/conexion.php</code> (puerto 3306 o 3307).</p>';
    exit;
}

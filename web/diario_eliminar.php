<?php
/* Eliminar una entrada del diario. Solo acepta POST (con token) desde el modal de diario.php. */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    redirigir('diario.php');
}
csrf_validar();

$idEntrada = filter_var($_POST['id'] ?? null, FILTER_VALIDATE_INT);

if ($idEntrada) {
    // "AND id_usuario" garantiza que solo se borre una entrada propia.
    $borrar = $pdo->prepare('DELETE FROM entrada_diario WHERE id_entrada = :id AND id_usuario = :u');
    $borrar->execute([':id' => $idEntrada, ':u' => $idUsuario]);
    if ($borrar->rowCount() > 0) {
        mensaje_flash('ok', 'Entrada eliminada.');
        redirigir('diario.php');
    }
}
mensaje_flash('error', 'No se pudo eliminar la entrada.');
redirigir('diario.php');

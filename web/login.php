<?php
/* Inicio de sesión: busca el correo y compara la contraseña con password_verify. */
require_once __DIR__ . '/includes/funciones.php';

if (hay_sesion()) {
    redirigir('panel.php');
}

$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();

    $correo = mb_strtolower(post('correo'));
    $clave  = (string) ($_POST['contrasena'] ?? '');

    $consulta = $pdo->prepare('SELECT id_usuario, nombres, contrasena FROM usuario WHERE correo = :correo');
    $consulta->execute([':correo' => $correo]);
    $usuario = $consulta->fetch();

    // Mismo mensaje si falla el correo o la contraseña (no revela cuál fue).
    if ($usuario && password_verify($clave, $usuario['contrasena'])) {
        session_regenerate_id(true);   // nuevo id de sesión: evita fijación de sesión
        $_SESSION['id_usuario'] = (int) $usuario['id_usuario'];
        $_SESSION['nombres']    = $usuario['nombres'];
        redirigir('panel.php');
    }
    $error = 'Correo o contraseña incorrectos.';
}

$tituloPagina = 'Iniciar sesión';
$modo = 'auth';
require __DIR__ . '/includes/cabecera.php';
?>
<main class="d-flex flex-column align-items-center justify-content-center min-vh-100 p-3">
  <div class="mc-card p-4 p-md-5" style="max-width: 520px; width: 100%;">
    <div class="text-center mb-4">
      <a href="index.php" class="mc-brand justify-content-center mb-3 text-decoration-none">
        <img src="img/logo-mindcare.png" alt="Logo MindCare"><span>MindCare</span>
      </a>
      <h1 class="mc-title mb-1" style="font-size:28px;">Bienvenida, bienvenido</h1>
      <p class="mc-subtitle mb-0">Inicia sesión para continuar.</p>
    </div>

    <?php mostrar_flash(); ?>
    <?php if ($error !== '') { mostrar_errores([$error]); } ?>

    <form method="post" action="login.php" data-validar>
      <?= csrf_campo() ?>
      <div class="mb-3">
        <label class="mc-label" for="correo">Correo electrónico</label>
        <input class="mc-input" type="email" id="correo" name="correo" required
               value="<?= e(post('correo')) ?>" placeholder="nombre@correo.com" autocomplete="username">
      </div>
      <div class="mb-4">
        <label class="mc-label" for="contrasena">Contraseña</label>
        <input class="mc-input" type="password" id="contrasena" name="contrasena" required
               autocomplete="current-password" placeholder="Tu contraseña">
      </div>
      <button type="submit" class="btn-mc w-100">Ingresar</button>
    </form>

    <p class="text-center mt-4 mb-0 mc-subtitle">¿Primera vez? <a href="registro.php" class="fw-bold">Crea tu espacio</a></p>
  </div>
</main>
<?php require __DIR__ . '/includes/pie.php'; ?>

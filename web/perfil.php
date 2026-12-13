<?php
/* Perfil: ver y editar datos personales, y cambiar la contraseña. */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

$consulta = $pdo->prepare('SELECT nombres, apellidos, cedula, fecha_nacimiento, correo, fecha_registro
                           FROM usuario WHERE id_usuario = :u');
$consulta->execute([':u' => $idUsuario]);
$usuario = $consulta->fetch();
if (!$usuario) {            // la cuenta ya no existe: se cierra la sesión
    redirigir('logout.php');
}

$erroresDatos = [];
$erroresClave = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();
    $accion = post('accion');

    // --- ACTUALIZAR DATOS ---
    if ($accion === 'datos') {
        $nombres   = post('nombres');
        $apellidos = post('apellidos');
        $fechaNac  = post('fecha_nacimiento');
        $correo    = mb_strtolower(post('correo'));

        if ($nombres === '' || mb_strlen($nombres) > 60)     { $erroresDatos[] = 'Escribe tus nombres (máximo 60 caracteres).'; }
        if ($apellidos === '' || mb_strlen($apellidos) > 60) { $erroresDatos[] = 'Escribe tus apellidos (máximo 60 caracteres).'; }
        $fecha = DateTime::createFromFormat('Y-m-d', $fechaNac);
        if (!$fecha || $fecha->format('Y-m-d') !== $fechaNac || $fechaNac > date('Y-m-d') || $fechaNac < '1900-01-01') {
            $erroresDatos[] = 'Escribe una fecha de nacimiento válida.';
        }
        if (!filter_var($correo, FILTER_VALIDATE_EMAIL) || mb_strlen($correo) > 120) {
            $erroresDatos[] = 'Escribe un correo válido.';
        }

        if (!$erroresDatos) {
            $repetido = $pdo->prepare('SELECT 1 FROM usuario WHERE correo = :correo AND id_usuario <> :u');
            $repetido->execute([':correo' => $correo, ':u' => $idUsuario]);
            if ($repetido->fetchColumn()) {
                $erroresDatos[] = 'Ese correo ya lo usa otra cuenta.';
            }
        }

        if (!$erroresDatos) {
            $actualizar = $pdo->prepare('UPDATE usuario SET nombres = :n, apellidos = :a, fecha_nacimiento = :f, correo = :c
                                         WHERE id_usuario = :u');
            $actualizar->execute([':n' => $nombres, ':a' => $apellidos, ':f' => $fechaNac, ':c' => $correo, ':u' => $idUsuario]);
            $_SESSION['nombres'] = $nombres;
            mensaje_flash('ok', 'Datos actualizados.');
            redirigir('perfil.php');
        }
        $usuario = array_merge($usuario, ['nombres' => $nombres, 'apellidos' => $apellidos,
                                          'fecha_nacimiento' => $fechaNac, 'correo' => $correo]);
    }

    // --- CAMBIAR CONTRASEÑA ---
    if ($accion === 'clave') {
        $actual    = (string) ($_POST['actual'] ?? '');
        $nueva     = (string) ($_POST['nueva'] ?? '');
        $confirmar = (string) ($_POST['confirmar'] ?? '');

        $hash = $pdo->prepare('SELECT contrasena FROM usuario WHERE id_usuario = :u');
        $hash->execute([':u' => $idUsuario]);
        if (!password_verify($actual, (string) $hash->fetchColumn())) {
            $erroresClave[] = 'La contraseña actual no es correcta.';
        }
        if (strlen($nueva) < 8)    { $erroresClave[] = 'La nueva contraseña debe tener al menos 8 caracteres.'; }
        if ($nueva !== $confirmar) { $erroresClave[] = 'Las contraseñas nuevas no coinciden.'; }

        if (!$erroresClave) {
            $cambiar = $pdo->prepare('UPDATE usuario SET contrasena = :h WHERE id_usuario = :u');
            $cambiar->execute([':h' => password_hash($nueva, PASSWORD_DEFAULT), ':u' => $idUsuario]);
            mensaje_flash('ok', 'Contraseña actualizada.');
            redirigir('perfil.php');
        }
    }
}

$tituloPagina = 'Mi perfil';
$modo = 'app';
$paginaActiva = 'perfil';
require __DIR__ . '/includes/cabecera.php';
?>
      <div style="max-width:760px;">
        <p class="mc-eyebrow mb-1">Perfil</p>
        <h1 class="mc-title mb-2" style="font-size:32px;">Tus datos</h1>
        <p class="mc-subtitle mb-4" style="font-size:16px;">Miembro desde el <?= e(fecha_corta(substr($usuario['fecha_registro'], 0, 10))) ?>.</p>

        <?php mostrar_errores($erroresDatos); ?>
        <form method="post" action="perfil.php" data-validar class="mc-card-soft p-4 mb-4">
          <?= csrf_campo() ?>
          <input type="hidden" name="accion" value="datos">
          <h2 class="mb-3" style="font-size:18px;font-weight:800;">Datos personales</h2>
          <div class="row g-3">
            <div class="col-12 col-md-6">
              <label class="mc-label" for="nombres">Nombres</label>
              <input class="mc-input" type="text" id="nombres" name="nombres" maxlength="60" required value="<?= e($usuario['nombres']) ?>">
            </div>
            <div class="col-12 col-md-6">
              <label class="mc-label" for="apellidos">Apellidos</label>
              <input class="mc-input" type="text" id="apellidos" name="apellidos" maxlength="60" required value="<?= e($usuario['apellidos']) ?>">
            </div>
            <div class="col-12 col-md-6">
              <label class="mc-label" for="cedula">Cédula</label>
              <input class="mc-input" type="text" id="cedula" value="<?= e($usuario['cedula']) ?>" disabled>
            </div>
            <div class="col-12 col-md-6">
              <label class="mc-label" for="fecha_nacimiento">Fecha de nacimiento</label>
              <input class="mc-input" type="date" id="fecha_nacimiento" name="fecha_nacimiento" required data-no-futura
                     max="<?= date('Y-m-d') ?>" value="<?= e($usuario['fecha_nacimiento']) ?>">
            </div>
            <div class="col-12">
              <label class="mc-label" for="correo">Correo electrónico</label>
              <input class="mc-input" type="email" id="correo" name="correo" maxlength="120" required value="<?= e($usuario['correo']) ?>">
            </div>
          </div>
          <div class="d-flex justify-content-end mt-4">
            <button type="submit" class="btn-mc px-4">Guardar cambios</button>
          </div>
        </form>

        <?php mostrar_errores($erroresClave); ?>
        <form method="post" action="perfil.php" data-validar class="mc-card-soft p-4 mb-4">
          <?= csrf_campo() ?>
          <input type="hidden" name="accion" value="clave">
          <h2 class="mb-3" style="font-size:18px;font-weight:800;">Cambiar contraseña</h2>
          <div class="row g-3">
            <div class="col-12">
              <label class="mc-label" for="actual">Contraseña actual</label>
              <input class="mc-input" type="password" id="actual" name="actual" required autocomplete="current-password">
            </div>
            <div class="col-12 col-md-6">
              <label class="mc-label" for="nueva">Contraseña nueva</label>
              <input class="mc-input" type="password" id="nueva" name="nueva" minlength="8" required autocomplete="new-password">
            </div>
            <div class="col-12 col-md-6">
              <label class="mc-label" for="confirmar">Confirmar contraseña nueva</label>
              <input class="mc-input" type="password" id="confirmar" name="confirmar" required data-igual-a="nueva" autocomplete="new-password">
            </div>
          </div>
          <div class="d-flex justify-content-end mt-4">
            <button type="submit" class="btn-mc px-4">Cambiar contraseña</button>
          </div>
        </form>

        <a href="logout.php" class="btn-mc-outline px-4">Cerrar sesión</a>
      </div>
<?php require __DIR__ . '/includes/pie.php'; ?>

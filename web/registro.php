<?php
/* Registro de usuario: valida, guarda el hash de la contraseña y manda al login. */
require_once __DIR__ . '/includes/funciones.php';

if (hay_sesion()) {
    redirigir('panel.php');
}

$errores = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();

    $nombres   = post('nombres');
    $apellidos = post('apellidos');
    $cedula    = post('cedula');
    $fechaNac  = post('fecha_nacimiento');
    $correo    = mb_strtolower(post('correo'));
    $clave     = (string) ($_POST['contrasena'] ?? '');
    $confirmar = (string) ($_POST['confirmar'] ?? '');

    // --- Validación en el servidor (la del navegador no basta) ---
    if ($nombres === '' || mb_strlen($nombres) > 60) {
        $errores[] = 'Escribe tus nombres (máximo 60 caracteres).';
    }
    if ($apellidos === '' || mb_strlen($apellidos) > 60) {
        $errores[] = 'Escribe tus apellidos (máximo 60 caracteres).';
    }
    if (!preg_match('/^[0-9]{6,15}$/', $cedula)) {
        $errores[] = 'La cédula debe tener entre 6 y 15 números, sin puntos.';
    }
    $fecha = DateTime::createFromFormat('Y-m-d', $fechaNac);
    if (!$fecha || $fecha->format('Y-m-d') !== $fechaNac || $fechaNac > date('Y-m-d') || $fechaNac < '1900-01-01') {
        $errores[] = 'Escribe una fecha de nacimiento válida.';
    }
    if (!filter_var($correo, FILTER_VALIDATE_EMAIL) || mb_strlen($correo) > 120) {
        $errores[] = 'Escribe un correo válido.';
    }
    if (strlen($clave) < 8) {
        $errores[] = 'La contraseña debe tener al menos 8 caracteres.';
    }
    if ($clave !== $confirmar) {
        $errores[] = 'Las contraseñas no coinciden.';
    }

    // --- Correo y cédula no se pueden repetir ---
    if (!$errores) {
        $consulta = $pdo->prepare('SELECT correo, cedula FROM usuario WHERE correo = :correo OR cedula = :cedula');
        $consulta->execute([':correo' => $correo, ':cedula' => $cedula]);
        foreach ($consulta->fetchAll() as $fila) {
            if ($fila['correo'] === $correo) {
                $errores[] = 'Ya existe una cuenta con ese correo.';
            }
            if ($fila['cedula'] === $cedula) {
                $errores[] = 'Ya existe una cuenta con esa cédula.';
            }
        }
        $errores = array_unique($errores);
    }

    // --- Guardar: la contraseña NUNCA se guarda en texto plano ---
    if (!$errores) {
        $insertar = $pdo->prepare(
            'INSERT INTO usuario (nombres, apellidos, cedula, fecha_nacimiento, correo, contrasena)
             VALUES (:nombres, :apellidos, :cedula, :fecha, :correo, :hash)'
        );
        $insertar->execute([
            ':nombres'   => $nombres,
            ':apellidos' => $apellidos,
            ':cedula'    => $cedula,
            ':fecha'     => $fechaNac,
            ':correo'    => $correo,
            ':hash'      => password_hash($clave, PASSWORD_DEFAULT),
        ]);
        mensaje_flash('ok', 'Cuenta creada. Ya puedes iniciar sesión.');
        redirigir('login.php');
    }
}

$tituloPagina = 'Crear cuenta';
$modo = 'auth';
require __DIR__ . '/includes/cabecera.php';
?>
<main class="d-flex flex-column align-items-center justify-content-center min-vh-100 p-3">
  <div class="mc-card p-4 p-md-5" style="max-width: 560px; width: 100%;">
    <div class="text-center mb-4">
      <a href="index.php" class="mc-brand justify-content-center mb-3 text-decoration-none">
        <img src="img/logo-mindcare.png" alt="Logo MindCare"><span>MindCare</span>
      </a>
      <h1 class="mc-title mb-1" style="font-size:28px;">Crea tu espacio</h1>
      <p class="mc-subtitle mb-0">Solo te toma un minuto.</p>
    </div>

    <?php mostrar_errores($errores); ?>

    <form method="post" action="registro.php" data-validar>
      <?= csrf_campo() ?>
      <div class="row g-3">
        <div class="col-12 col-md-6">
          <label class="mc-label" for="nombres">Nombres</label>
          <input class="mc-input" type="text" id="nombres" name="nombres" maxlength="60" required
                 value="<?= e(post('nombres')) ?>" placeholder="Camila">
        </div>
        <div class="col-12 col-md-6">
          <label class="mc-label" for="apellidos">Apellidos</label>
          <input class="mc-input" type="text" id="apellidos" name="apellidos" maxlength="60" required
                 value="<?= e(post('apellidos')) ?>" placeholder="Rojas Herrera">
        </div>
        <div class="col-12 col-md-6">
          <label class="mc-label" for="cedula">Cédula</label>
          <input class="mc-input" type="text" id="cedula" name="cedula" inputmode="numeric" maxlength="15" required
                 data-patron="^[0-9]{6,15}$" data-mensaje="Solo números, entre 6 y 15 dígitos."
                 value="<?= e(post('cedula')) ?>" placeholder="1143987654">
        </div>
        <div class="col-12 col-md-6">
          <label class="mc-label" for="fecha_nacimiento">Fecha de nacimiento</label>
          <input class="mc-input" type="date" id="fecha_nacimiento" name="fecha_nacimiento" required data-no-futura
                 max="<?= date('Y-m-d') ?>" value="<?= e(post('fecha_nacimiento')) ?>">
        </div>
        <div class="col-12">
          <label class="mc-label" for="correo">Correo electrónico</label>
          <input class="mc-input" type="email" id="correo" name="correo" maxlength="120" required
                 value="<?= e(post('correo')) ?>" placeholder="nombre@correo.com">
        </div>
        <div class="col-12 col-md-6">
          <label class="mc-label" for="contrasena">Contraseña</label>
          <input class="mc-input" type="password" id="contrasena" name="contrasena" minlength="8" required
                 autocomplete="new-password" placeholder="Mínimo 8 caracteres">
        </div>
        <div class="col-12 col-md-6">
          <label class="mc-label" for="confirmar">Confirmar contraseña</label>
          <input class="mc-input" type="password" id="confirmar" name="confirmar" required
                 data-igual-a="contrasena" autocomplete="new-password" placeholder="Repite la contraseña">
        </div>
      </div>
      <button type="submit" class="btn-mc w-100 mt-4">Registrarme</button>
    </form>

    <p class="text-center mt-4 mb-0 mc-subtitle">¿Ya tienes cuenta? <a href="login.php" class="fw-bold">Inicia sesión</a></p>
  </div>
</main>
<?php require __DIR__ . '/includes/pie.php'; ?>

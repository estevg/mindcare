<?php
/*
 * Cabecera común. La página define antes de incluirla:
 *   $tituloPagina  texto de <title>
 *   $modo          'app' (con menú lateral), 'publico' (barra superior) o 'auth' (solo tarjeta)
 *   $paginaActiva  id de la sección marcada en el menú (solo modo 'app')
 */
$modo = $modo ?? 'publico';
$paginaActiva = $paginaActiva ?? '';
?>
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MindCare · <?= e($tituloPagina ?? 'Tu entrenador emocional') ?></title>
  <link rel="icon" href="img/logo-mindcare.png">
  <!-- Framework: Bootstrap 5 (CDN, igual que la maqueta de GA5) -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link href="css/estilos.css" rel="stylesheet">
</head>
<body>
<?php if ($modo === 'app'): ?>
  <div class="mc-app">
    <?php require __DIR__ . '/menu.php'; ?>
    <main class="mc-main">
      <?php mostrar_flash(); ?>
<?php elseif ($modo === 'publico'): ?>
  <header class="mc-topbar">
    <div class="container d-flex align-items-center justify-content-between flex-wrap gap-2">
      <a href="index.php" class="mc-brand text-decoration-none">
        <img src="img/logo-mindcare.png" alt="Logo MindCare">
        <span>MindCare</span>
      </a>
      <nav class="d-flex align-items-center gap-3 flex-wrap" aria-label="Navegación principal">
        <a href="index.php">Inicio</a>
        <a href="tutorial.php">Tutorial</a>
        <?php if (hay_sesion()): ?>
          <a href="panel.php" class="btn-mc px-4" style="height:42px;font-size:15px;">Ir a mi panel</a>
        <?php else: ?>
          <a href="login.php">Iniciar sesión</a>
          <a href="registro.php" class="btn-mc px-4" style="height:42px;font-size:15px;">Crear cuenta</a>
        <?php endif; ?>
      </nav>
    </div>
  </header>
<?php endif; ?>

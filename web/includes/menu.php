<?php
/* Menú lateral de la app (versión PHP del menu-lateral.js de la maqueta). */
$opcionesMenu = [
    ['id' => 'inicio',          'texto' => 'Inicio',               'enlace' => 'panel.php',           'color' => '#2f6d94'],
    ['id' => 'evaluacion',      'texto' => 'Evaluación emocional', 'enlace' => 'evaluacion.php',      'color' => '#7fb0c9'],
    ['id' => 'actividades',     'texto' => 'Actividades',          'enlace' => 'actividades.php',     'color' => '#5aa07f'],
    ['id' => 'diario',          'texto' => 'Diario',               'enlace' => 'diario.php',          'color' => '#c99a3f'],
    ['id' => 'recomendaciones', 'texto' => 'Recomendaciones',      'enlace' => 'recomendaciones.php', 'color' => '#8a6fc0'],
    ['id' => 'perfil',          'texto' => 'Perfil',               'enlace' => 'perfil.php',          'color' => '#61707a'],
];
?>
<aside class="mc-sidebar" id="menuLateral">
  <div class="mc-brand px-2 pb-4" style="gap:11px;">
    <img src="img/logo-mindcare.png" alt="Logo MindCare" style="width:40px;height:40px;">
    <span style="font-size:21px;">MindCare</span>
    <button type="button" class="btn-mc-soft px-3 py-2 mc-menu-boton" id="botonMenu"
            aria-controls="menuLateral" aria-expanded="false">Menú</button>
  </div>
  <div class="mc-menu-contenido">
    <nav class="d-flex flex-column gap-1" aria-label="Menú de MindCare">
      <?php foreach ($opcionesMenu as $opcion): ?>
        <a class="mc-nav-link<?= $opcion['id'] === $paginaActiva ? ' active' : '' ?>"
           href="<?= e($opcion['enlace']) ?>">
          <span class="dot" style="background:<?= e($opcion['color']) ?>;"></span> <?= e($opcion['texto']) ?>
        </a>
      <?php endforeach; ?>
    </nav>
    <div class="mt-auto d-flex flex-column gap-2">
      <a href="tutorial.php" class="mc-nav-link">Tutorial del proyecto</a>
      <a href="logout.php" class="mc-nav-link" style="border:1px solid #e4ebef;">
        <span aria-hidden="true" class="fw-bold">&#10230;</span> Cerrar sesión
      </a>
    </div>
  </div>
</aside>

<?php
/* Panel: resumen de los últimos 7 días y accesos a cada módulo. */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

$hoy = date('Y-m-d');
$hace7 = date('Y-m-d', strtotime('-6 days'));

// ¿Ya registró la evaluación de hoy?
$consulta = $pdo->prepare('SELECT 1 FROM evaluacion WHERE id_usuario = :u AND fecha = :f');
$consulta->execute([':u' => $idUsuario, ':f' => $hoy]);
$evaluoHoy = (bool) $consulta->fetchColumn();

// Promedios de los últimos 7 días
$consulta = $pdo->prepare(
    'SELECT COUNT(*) AS total, AVG(animo) AS animo, AVG(ansiedad) AS ansiedad, AVG(estres) AS estres
     FROM evaluacion WHERE id_usuario = :u AND fecha BETWEEN :desde AND :hasta'
);
$consulta->execute([':u' => $idUsuario, ':desde' => $hace7, ':hasta' => $hoy]);
$resumen = $consulta->fetch();

// Contadores generales
$contar = function (string $tabla) use ($pdo, $idUsuario): int {
    // El nombre de tabla viene de este archivo (no del usuario), por eso se puede concatenar.
    $c = $pdo->prepare("SELECT COUNT(*) FROM $tabla WHERE id_usuario = :u");
    $c->execute([':u' => $idUsuario]);
    return (int) $c->fetchColumn();
};
$totalEvaluaciones = $contar('evaluacion');
$totalActividades  = $contar('actividad_realizada');
$totalDiario       = $contar('entrada_diario');

/** Convierte un promedio 0-10 en texto: Baja / Media / Alta. */
function nivel(float $promedio): string
{
    return $promedio >= 7 ? 'Alta' : ($promedio >= 4 ? 'Media' : 'Baja');
}

$hayDatos = (int) $resumen['total'] > 0;
if ($hayDatos) {
    $animo = (float) $resumen['animo'];
    $estadoAnimo = $animo >= 7 ? 'Positivo' : ($animo >= 4 ? 'Estable' : 'Bajo');
}

$tituloPagina = 'Mi panel';
$modo = 'app';
$paginaActiva = 'inicio';
require __DIR__ . '/includes/cabecera.php';
?>
      <p class="mc-eyebrow mb-1"><?= e(fecha_larga_hoy()) ?></p>
      <h1 class="mc-title mb-2" style="font-size:34px;">Hola, <?= e($_SESSION['nombres']) ?>. ¿Cómo te sientes hoy?</h1>
      <p class="mc-subtitle mb-4" style="font-size:17px;">Tómate un momento para ti. Estás a un paso de tu bienestar diario.</p>

      <div class="row g-4 mb-4">
        <div class="col-12 col-lg-7">
          <div class="mc-hero p-4 h-100">
            <p class="mb-1" style="font-size:14px;font-weight:600;letter-spacing:.05em;text-transform:uppercase;color:#bcd6e5;">Resumen emocional</p>
            <p class="mb-4" style="font-size:15px;color:#d6e6ef;">Últimos 7 días</p>
            <?php if ($hayDatos): ?>
              <div class="d-flex align-items-baseline gap-3 mb-4">
                <span style="font-size:52px;font-weight:800;letter-spacing:-0.03em;"><?= e($estadoAnimo) ?></span>
                <span style="font-size:15px;color:#bcd6e5;">ánimo predominante</span>
              </div>
              <div class="d-flex gap-4 flex-wrap">
                <div><div style="font-size:26px;font-weight:800;"><?= e(number_format($animo, 1)) ?>/10</div><div style="font-size:13.5px;color:#bcd6e5;">Ánimo</div></div>
                <div><div style="font-size:26px;font-weight:800;"><?= e(nivel((float) $resumen['ansiedad'])) ?></div><div style="font-size:13.5px;color:#bcd6e5;">Ansiedad</div></div>
                <div><div style="font-size:26px;font-weight:800;"><?= e(nivel((float) $resumen['estres'])) ?></div><div style="font-size:13.5px;color:#bcd6e5;">Estrés</div></div>
              </div>
            <?php else: ?>
              <p style="font-size:20px;font-weight:700;">Aún no hay evaluaciones esta semana.</p>
              <p style="color:#d6e6ef;">Cuando registres tu primera evaluación verás aquí tu resumen.</p>
            <?php endif; ?>
          </div>
        </div>
        <div class="col-12 col-lg-5">
          <div class="mc-card-soft p-4 h-100 d-flex flex-column justify-content-center">
            <?php if ($evaluoHoy): ?>
              <p class="mb-2" style="font-size:15px;font-weight:700;color:#2f7a48;">Ya registraste tu evaluación de hoy</p>
              <p class="mc-subtitle mb-3" style="font-size:14.5px;line-height:1.55;">Revisa tus recomendaciones o escribe en tu diario.</p>
              <a href="recomendaciones.php" class="btn-mc" style="height:50px;">Ver recomendaciones</a>
            <?php else: ?>
              <p class="mb-2" style="font-size:15px;font-weight:700;color:#1e3a4e;">Aún no registras hoy</p>
              <p class="mc-subtitle mb-3" style="font-size:14.5px;line-height:1.55;">Registra cómo te sientes para recibir recomendaciones personalizadas.</p>
              <a href="evaluacion.php" class="btn-mc" style="height:50px;">Hacer evaluación</a>
            <?php endif; ?>
          </div>
        </div>
      </div>

      <div class="row g-3 mb-4">
        <div class="col-4"><div class="mc-card-soft p-3 text-center"><div style="font-size:28px;font-weight:800;color:#2f6d94;"><?= $totalEvaluaciones ?></div><div class="mc-subtitle" style="font-size:13.5px;">Evaluaciones</div></div></div>
        <div class="col-4"><div class="mc-card-soft p-3 text-center"><div style="font-size:28px;font-weight:800;color:#5aa07f;"><?= $totalActividades ?></div><div class="mc-subtitle" style="font-size:13.5px;">Actividades hechas</div></div></div>
        <div class="col-4"><div class="mc-card-soft p-3 text-center"><div style="font-size:28px;font-weight:800;color:#c99a3f;"><?= $totalDiario ?></div><div class="mc-subtitle" style="font-size:13.5px;">Entradas de diario</div></div></div>
      </div>

      <h2 class="mc-title mb-3" style="font-size:20px;">Explora tu espacio</h2>
      <div class="row g-4">
        <?php
        $tarjetas = [
            ['evaluacion.php',      '◔', '#e7f0f5', '#2f6d94', 'Evaluación emocional', 'Registra tu ánimo, ansiedad y estrés.'],
            ['actividades.php',     '❋', '#e8f2ec', '#5aa07f', 'Actividades',          'Respiración, mindfulness y journaling.'],
            ['diario.php',          '✎', '#f7f0e2', '#c99a3f', 'Diario',               'Escribe cómo te sientes hoy.'],
            ['recomendaciones.php', '✦', '#efeaf7', '#8a6fc0', 'Recomendaciones',      'Sugerencias según tu evaluación.'],
            ['perfil.php',          '☺', '#eef2f4', '#61707a', 'Perfil',               'Tus datos y tu contraseña.'],
        ];
        foreach ($tarjetas as [$enlace, $icono, $fondo, $color, $titulo, $texto]): ?>
        <div class="col-12 col-md-6 col-xl-4">
          <a href="<?= e($enlace) ?>" class="mc-card-soft p-4 d-flex flex-column gap-2 h-100 text-decoration-none">
            <span class="d-flex align-items-center justify-content-center" style="width:44px;height:44px;border-radius:12px;background:<?= $fondo ?>;color:<?= $color ?>;font-size:20px;font-weight:800;"><?= $icono ?></span>
            <span style="font-size:17px;font-weight:800;color:#1e3a4e;"><?= e($titulo) ?></span>
            <span class="mc-subtitle" style="font-size:14px;"><?= e($texto) ?></span>
          </a>
        </div>
        <?php endforeach; ?>
      </div>
<?php require __DIR__ . '/includes/pie.php'; ?>

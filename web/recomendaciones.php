<?php
/* Recomendaciones: lista las sugerencias guardadas para el usuario. */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

$consulta = $pdo->prepare(
    'SELECT r.fecha, r.motivo, a.titulo, a.categoria, a.duracion
     FROM recomendacion r JOIN actividad a ON a.id_actividad = r.id_actividad
     WHERE r.id_usuario = :u ORDER BY r.fecha DESC, r.id_recomendacion DESC'
);
$consulta->execute([':u' => $idUsuario]);
$recomendaciones = $consulta->fetchAll();

$tituloPagina = 'Recomendaciones';
$modo = 'app';
$paginaActiva = 'recomendaciones';
require __DIR__ . '/includes/cabecera.php';
?>
      <div style="max-width:760px;">
        <p class="mc-eyebrow mb-1">Recomendaciones</p>
        <h1 class="mc-title mb-2" style="font-size:32px;">Pensadas para ti</h1>
        <p class="mc-subtitle mb-4" style="font-size:16px;">Se crean a partir de cómo registras tu día en la evaluación.</p>

        <?php if (!$recomendaciones): ?>
          <div class="mc-card-soft p-4">
            <p class="mc-subtitle mb-3">Aún no tienes recomendaciones. Aparecen cuando una evaluación muestra ansiedad o estrés altos, o un ánimo bajo.</p>
            <a href="evaluacion.php" class="btn-mc px-4" style="height:46px;">Hacer una evaluación</a>
          </div>
        <?php endif; ?>
        <div class="d-flex flex-column gap-3">
          <?php foreach ($recomendaciones as $rec): ?>
          <div class="mc-card-soft p-4" style="border-radius:16px;">
            <div class="d-flex align-items-center gap-2 mb-2">
              <span class="mc-chip" style="<?= e(estilo_categoria($rec['categoria'])) ?>"><?= e($rec['categoria']) ?></span>
              <span class="mc-subtitle" style="font-size:13.5px;"><?= (int) $rec['duracion'] ?> min · <?= e(fecha_corta($rec['fecha'])) ?></span>
            </div>
            <h2 class="mb-1" style="font-size:18px;font-weight:800;color:#1e3a4e;"><?= e($rec['titulo']) ?></h2>
            <p class="mc-subtitle mb-3" style="font-size:14.5px;"><?= e($rec['motivo']) ?></p>
            <a href="actividades.php?categoria=<?= urlencode($rec['categoria']) ?>" class="btn-mc-soft px-4 py-2 d-inline-block text-decoration-none">Ver actividad</a>
          </div>
          <?php endforeach; ?>
        </div>
      </div>
<?php require __DIR__ . '/includes/pie.php'; ?>

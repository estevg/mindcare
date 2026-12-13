<?php
/* Evaluación diaria: crear (ánimo, ansiedad, estrés de 0 a 10) y listar el historial. */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

$errores = [];

/** Convierte un valor a entero entre 0 y 10; devuelve null si no es válido. */
function escala(string $campo): ?int
{
    return filter_var($_POST[$campo] ?? null, FILTER_VALIDATE_INT, ['options' => ['min_range' => 0, 'max_range' => 10]])
        ?? null;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();

    $animo    = escala('animo');
    $ansiedad = escala('ansiedad');
    $estres   = escala('estres');
    $nota     = post('nota');

    if ($animo === null || $ansiedad === null || $estres === null) {
        $errores[] = 'Ánimo, ansiedad y estrés deben ser números entre 0 y 10.';
    }
    if (mb_strlen($nota) > 1000) {
        $errores[] = 'La nota es demasiado larga (máximo 1000 caracteres).';
    }

    // La BD solo permite una evaluación por usuario y día (UNIQUE).
    if (!$errores) {
        $existe = $pdo->prepare('SELECT 1 FROM evaluacion WHERE id_usuario = :u AND fecha = :f');
        $existe->execute([':u' => $idUsuario, ':f' => date('Y-m-d')]);
        if ($existe->fetchColumn()) {
            $errores[] = 'Ya registraste tu evaluación de hoy. Podrás hacer otra mañana.';
        }
    }

    if (!$errores) {
        $insertar = $pdo->prepare(
            'INSERT INTO evaluacion (id_usuario, fecha, animo, ansiedad, estres, nota)
             VALUES (:u, :fecha, :animo, :ansiedad, :estres, :nota)'
        );
        $insertar->execute([
            ':u' => $idUsuario, ':fecha' => date('Y-m-d'),
            ':animo' => $animo, ':ansiedad' => $ansiedad, ':estres' => $estres,
            ':nota' => $nota === '' ? null : $nota,
        ]);
        generar_recomendaciones($pdo, $idUsuario, $animo, $ansiedad, $estres);
        mensaje_flash('ok', 'Evaluación guardada. Revisa tus recomendaciones.');
        redirigir('evaluacion.php');
    }
}

// Historial: las últimas 30 evaluaciones
$consulta = $pdo->prepare('SELECT fecha, animo, ansiedad, estres, nota FROM evaluacion
                           WHERE id_usuario = :u ORDER BY fecha DESC LIMIT 30');
$consulta->execute([':u' => $idUsuario]);
$historial = $consulta->fetchAll();

$yaHoy = $historial && $historial[0]['fecha'] === date('Y-m-d');

// Valores iniciales de los deslizadores (o los enviados si hubo error)
$valores = ['animo' => post('animo') !== '' ? post('animo') : '7',
            'ansiedad' => post('ansiedad') !== '' ? post('ansiedad') : '3',
            'estres' => post('estres') !== '' ? post('estres') : '5'];

$tituloPagina = 'Evaluación emocional';
$modo = 'app';
$paginaActiva = 'evaluacion';
require __DIR__ . '/includes/cabecera.php';
?>
      <div style="max-width:760px;">
        <p class="mc-eyebrow mb-1">Evaluación diaria</p>
        <h1 class="mc-title mb-2" style="font-size:32px;">Registra cómo te sientes hoy</h1>
        <p class="mc-subtitle mb-4" style="font-size:16px;">Mueve cada escala según cómo te has sentido durante el día (0 a 10).</p>

        <?php mostrar_errores($errores); ?>

        <?php if ($yaHoy): ?>
          <div class="mc-alert-ok mb-4"><span class="mc-ok-icon">&#10003;</span>Ya registraste tu evaluación de hoy.</div>
        <?php else: ?>
        <form method="post" action="evaluacion.php" data-validar class="mb-5">
          <?= csrf_campo() ?>
          <div class="mc-card-soft p-4 d-flex flex-column gap-4">
            <?php
            $escalas = [
                'animo'    => ['Ánimo',    'Bajo → Alto'],
                'ansiedad' => ['Ansiedad', 'Nada → Mucha'],
                'estres'   => ['Estrés',   'Nada → Mucho'],
            ];
            foreach ($escalas as $campo => [$etiqueta, $ayuda]): ?>
            <div>
              <div class="d-flex justify-content-between align-items-center mb-2">
                <label class="fw-bold" for="<?= $campo ?>" style="font-size:16px;color:#1e3a4e;"><?= $etiqueta ?>
                  <span class="mc-subtitle ms-2" style="font-size:14px;font-weight:500;"><?= $ayuda ?></span></label>
                <output class="mc-valor" id="valor_<?= $campo ?>"><?= e($valores[$campo]) ?></output>
              </div>
              <input type="range" class="form-range" id="<?= $campo ?>" name="<?= $campo ?>"
                     min="0" max="10" step="1" value="<?= e($valores[$campo]) ?>" data-salida="valor_<?= $campo ?>">
            </div>
            <?php endforeach; ?>
            <div>
              <label for="nota" class="fw-bold d-block mb-2" style="font-size:16px;color:#1e3a4e;">
                ¿Quieres contar algo más? <span style="font-weight:500;color:#8a97a0;font-size:14px;">(opcional)</span>
              </label>
              <textarea id="nota" name="nota" class="mc-input" rows="3" maxlength="1000"
                        placeholder="Escribe lo que tengas en mente…"><?= e(post('nota')) ?></textarea>
            </div>
          </div>
          <div class="d-flex justify-content-end mt-3">
            <button type="submit" class="btn-mc px-4">Guardar evaluación</button>
          </div>
        </form>
        <?php endif; ?>

        <h2 class="mc-title mb-3" style="font-size:20px;">Tu historial</h2>
        <?php if (!$historial): ?>
          <div class="mc-card-soft p-4 mc-subtitle">Todavía no tienes evaluaciones guardadas.</div>
        <?php else: ?>
          <div class="mc-card-soft p-0" style="overflow:hidden;">
            <div class="table-responsive">
              <table class="table align-middle mb-0">
                <thead>
                  <tr><th>Fecha</th><th class="text-center">Ánimo</th><th class="text-center">Ansiedad</th><th class="text-center">Estrés</th><th>Nota</th></tr>
                </thead>
                <tbody>
                <?php foreach ($historial as $fila): ?>
                  <tr>
                    <td><?= e(fecha_corta($fila['fecha'])) ?></td>
                    <td class="text-center fw-bold"><?= (int) $fila['animo'] ?></td>
                    <td class="text-center fw-bold"><?= (int) $fila['ansiedad'] ?></td>
                    <td class="text-center fw-bold"><?= (int) $fila['estres'] ?></td>
                    <td class="mc-subtitle"><?= e($fila['nota'] ?? '—') ?></td>
                  </tr>
                <?php endforeach; ?>
                </tbody>
              </table>
            </div>
          </div>
        <?php endif; ?>
      </div>
<?php require __DIR__ . '/includes/pie.php'; ?>

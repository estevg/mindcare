<?php
/* Diario emocional: crear entrada, listar, y botones para editar y eliminar. */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

$errores = [];

// --- CREAR ---
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();

    $emocion = post('emocion');
    $texto   = post('texto');

    if (!in_array($emocion, EMOCIONES, true)) {
        $errores[] = 'Elige cómo te sientes.';
    }
    if ($texto === '' || mb_strlen($texto) > 2000) {
        $errores[] = 'Escribe tu entrada (máximo 2000 caracteres).';
    }

    if (!$errores) {
        $insertar = $pdo->prepare('INSERT INTO entrada_diario (id_usuario, fecha, emocion, texto)
                                   VALUES (:u, :fecha, :emocion, :texto)');
        $insertar->execute([':u' => $idUsuario, ':fecha' => date('Y-m-d'), ':emocion' => $emocion, ':texto' => $texto]);
        mensaje_flash('ok', 'Entrada guardada en tu diario.');
        redirigir('diario.php');
    }
}

// --- LISTAR (las más recientes primero) ---
$consulta = $pdo->prepare('SELECT id_entrada, fecha, emocion, texto FROM entrada_diario
                           WHERE id_usuario = :u ORDER BY fecha DESC, id_entrada DESC');
$consulta->execute([':u' => $idUsuario]);
$entradas = $consulta->fetchAll();

$tituloPagina = 'Diario emocional';
$modo = 'app';
$paginaActiva = 'diario';
require __DIR__ . '/includes/cabecera.php';
?>
      <div style="max-width:760px;">
        <p class="mc-eyebrow mb-1">Diario emocional</p>
        <h1 class="mc-title mb-2" style="font-size:32px;">Tu diario</h1>
        <p class="mc-subtitle mb-4" style="font-size:16px;">Escribir lo que sientes ayuda a ordenar tus pensamientos.</p>

        <?php mostrar_errores($errores); ?>

        <!-- Nueva entrada -->
        <form method="post" action="diario.php" data-validar class="mc-card-soft p-4 mb-5">
          <?= csrf_campo() ?>
          <span class="fw-bold d-block mb-3" style="font-size:15px;color:#1e3a4e;">¿Cómo te sientes?</span>
          <div class="d-flex flex-wrap gap-2 mb-4" data-grupo="emocion" role="radiogroup" aria-label="Emoción">
            <?php foreach (EMOCIONES as $i => $emo): ?>
              <span class="mc-opcion">
                <input type="radio" name="emocion" id="emo<?= $i ?>" value="<?= e($emo) ?>" required
                       <?= post('emocion') === $emo ? 'checked' : '' ?>>
                <label class="mc-pill" for="emo<?= $i ?>"><?= e($emo) ?></label>
              </span>
            <?php endforeach; ?>
          </div>
          <label for="texto" class="fw-bold d-block mb-2" style="font-size:15px;color:#1e3a4e;">Tu entrada de hoy</label>
          <textarea id="texto" name="texto" class="mc-input" rows="5" maxlength="2000" required
                    placeholder="Hoy me sentí…" style="line-height:1.6;"><?= e(post('texto')) ?></textarea>
          <div class="d-flex justify-content-end mt-3">
            <button type="submit" class="btn-mc px-4" style="height:50px;">Guardar entrada</button>
          </div>
        </form>

        <!-- Entradas anteriores -->
        <h2 class="mc-title mb-3" style="font-size:20px;">Entradas anteriores</h2>
        <?php if (!$entradas): ?>
          <div class="mc-card-soft p-4 mc-subtitle">Aún no has escrito nada. Tu primera entrada aparecerá aquí.</div>
        <?php endif; ?>
        <div class="d-flex flex-column gap-3">
          <?php foreach ($entradas as $entrada): ?>
          <div class="mc-card-soft d-flex justify-content-between align-items-start gap-3" style="border-radius:16px;padding:20px 22px;">
            <div style="min-width:0;">
              <div class="d-flex align-items-center gap-2 mb-2">
                <span class="mc-chip" style="<?= e(estilo_emocion($entrada['emocion'])) ?>"><?= e($entrada['emocion']) ?></span>
                <span style="font-size:13.5px;color:#8a97a0;"><?= e(fecha_corta($entrada['fecha'])) ?></span>
              </div>
              <p class="mb-0" style="font-size:15px;color:#4a5a64;line-height:1.55;white-space:pre-line;overflow-wrap:anywhere;"><?= e($entrada['texto']) ?></p>
            </div>
            <div class="d-flex gap-2 flex-shrink-0">
              <a href="diario_editar.php?id=<?= (int) $entrada['id_entrada'] ?>" class="btn-mc-outline" style="height:38px;padding:0 18px;font-size:14px;">Editar</a>
              <button type="button" class="btn-mc-outline" style="height:38px;padding:0 18px;font-size:14px;color:#a83b34;"
                      data-bs-toggle="modal" data-bs-target="#modalEliminar"
                      data-id="<?= (int) $entrada['id_entrada'] ?>"
                      data-resumen="<?= e($entrada['emocion'] . ' · ' . fecha_corta($entrada['fecha'])) ?>">Eliminar</button>
            </div>
          </div>
          <?php endforeach; ?>
        </div>
      </div>

      <!-- Modal de confirmación para eliminar (en lugar de confirm() del navegador) -->
      <div class="modal fade" id="modalEliminar" tabindex="-1" aria-labelledby="tituloModalEliminar" aria-hidden="true">
        <div class="modal-dialog modal-dialog-centered">
          <form method="post" action="diario_eliminar.php" class="modal-content" style="border-radius:20px;">
            <?= csrf_campo() ?>
            <input type="hidden" name="id" value="">
            <div class="modal-header border-0 pb-0">
              <h2 class="modal-title mc-title" id="tituloModalEliminar" style="font-size:20px;">¿Eliminar esta entrada?</h2>
              <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Cerrar"></button>
            </div>
            <div class="modal-body">
              <p class="mb-1">Vas a borrar la entrada: <strong id="resumenEliminar"></strong></p>
              <p class="mc-subtitle mb-0">Esta acción no se puede deshacer.</p>
            </div>
            <div class="modal-footer border-0 pt-0">
              <button type="button" class="btn-mc-outline px-4" style="height:46px;" data-bs-dismiss="modal">Cancelar</button>
              <button type="submit" class="btn-mc px-4" style="height:46px;background:#c74b42;box-shadow:none;">Sí, eliminar</button>
            </div>
          </form>
        </div>
      </div>
<?php require __DIR__ . '/includes/pie.php'; ?>

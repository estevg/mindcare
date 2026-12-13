<?php
/* Editar una entrada del diario (solo si pertenece al usuario con sesión). */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

$idEntrada = filter_var($_GET['id'] ?? $_POST['id'] ?? null, FILTER_VALIDATE_INT);

// Se busca la entrada Y se exige que sea del usuario: nadie edita el diario de otra persona.
$consulta = $pdo->prepare('SELECT id_entrada, fecha, emocion, texto FROM entrada_diario
                           WHERE id_entrada = :id AND id_usuario = :u');
$consulta->execute([':id' => $idEntrada, ':u' => $idUsuario]);
$entrada = $consulta->fetch();

if (!$entrada) {
    mensaje_flash('error', 'No encontramos esa entrada.');
    redirigir('diario.php');
}

$errores = [];
$emocion = $entrada['emocion'];
$texto   = $entrada['texto'];

// --- ACTUALIZAR ---
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();

    $emocion = post('emocion');
    $texto   = post('texto');

    if (!in_array($emocion, EMOCIONES, true)) {
        $errores[] = 'Elige cómo te sentías.';
    }
    if ($texto === '' || mb_strlen($texto) > 2000) {
        $errores[] = 'Escribe tu entrada (máximo 2000 caracteres).';
    }

    if (!$errores) {
        $actualizar = $pdo->prepare('UPDATE entrada_diario SET emocion = :emocion, texto = :texto
                                     WHERE id_entrada = :id AND id_usuario = :u');
        $actualizar->execute([':emocion' => $emocion, ':texto' => $texto, ':id' => $idEntrada, ':u' => $idUsuario]);
        mensaje_flash('ok', 'Cambios guardados.');
        redirigir('diario.php');
    }
}

$tituloPagina = 'Editar entrada';
$modo = 'app';
$paginaActiva = 'diario';
require __DIR__ . '/includes/cabecera.php';
?>
      <div style="max-width:760px;">
        <p class="mc-eyebrow mb-1">Diario emocional</p>
        <h1 class="mc-title mb-2" style="font-size:32px;">Editar entrada</h1>
        <p class="mc-subtitle mb-4" style="font-size:16px;">Entrada del <?= e(fecha_corta($entrada['fecha'])) ?>.</p>

        <?php mostrar_errores($errores); ?>

        <form method="post" action="diario_editar.php?id=<?= (int) $idEntrada ?>" data-validar class="mc-card-soft p-4">
          <?= csrf_campo() ?>
          <input type="hidden" name="id" value="<?= (int) $idEntrada ?>">
          <span class="fw-bold d-block mb-3" style="font-size:15px;color:#1e3a4e;">¿Cómo te sentías?</span>
          <div class="d-flex flex-wrap gap-2 mb-4" data-grupo="emocion" role="radiogroup" aria-label="Emoción">
            <?php foreach (EMOCIONES as $i => $emo): ?>
              <span class="mc-opcion">
                <input type="radio" name="emocion" id="emo<?= $i ?>" value="<?= e($emo) ?>" required
                       <?= $emocion === $emo ? 'checked' : '' ?>>
                <label class="mc-pill" for="emo<?= $i ?>"><?= e($emo) ?></label>
              </span>
            <?php endforeach; ?>
          </div>
          <label for="texto" class="fw-bold d-block mb-2" style="font-size:15px;color:#1e3a4e;">Tu entrada</label>
          <textarea id="texto" name="texto" class="mc-input" rows="6" maxlength="2000" required
                    style="line-height:1.6;"><?= e($texto) ?></textarea>
          <div class="d-flex justify-content-between gap-2 mt-3">
            <a href="diario.php" class="btn-mc-outline px-4">Cancelar</a>
            <button type="submit" class="btn-mc px-4">Guardar cambios</button>
          </div>
        </form>
      </div>
<?php require __DIR__ . '/includes/pie.php'; ?>

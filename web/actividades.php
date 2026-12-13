<?php
/* Actividades: lista con filtros por categoría y duración, y botón "marcar como realizada". */
require_once __DIR__ . '/includes/funciones.php';
$idUsuario = exigir_sesion();

const DURACIONES = [5, 10, 15];   // minutos disponibles en el catálogo

// --- Filtros (vienen por GET; se validan contra listas permitidas) ---
$categoria = $_GET['categoria'] ?? '';
$duracion  = $_GET['duracion'] ?? '';
if (!in_array($categoria, CATEGORIAS, true)) {
    $categoria = '';
}
$duracion = in_array((int) $duracion, DURACIONES, true) ? (int) $duracion : 0;

// Texto para volver a la misma lista filtrada después de marcar una actividad
$parametros = array_filter(['categoria' => $categoria, 'duracion' => $duracion ?: '']);
$volver = 'actividades.php' . ($parametros ? '?' . http_build_query($parametros) : '');

// --- MARCAR COMO REALIZADA ---
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_validar();
    $idActividad = filter_var($_POST['id_actividad'] ?? null, FILTER_VALIDATE_INT);

    $buscar = $pdo->prepare('SELECT titulo FROM actividad WHERE id_actividad = :id');
    $buscar->execute([':id' => $idActividad]);
    $titulo = $buscar->fetchColumn();

    if ($titulo) {
        $registrar = $pdo->prepare('INSERT INTO actividad_realizada (id_usuario, id_actividad, fecha)
                                    VALUES (:u, :a, :f)');
        $registrar->execute([':u' => $idUsuario, ':a' => $idActividad, ':f' => date('Y-m-d')]);
        mensaje_flash('ok', "¡Bien hecho! Marcaste «{$titulo}» como realizada.");
    } else {
        mensaje_flash('error', 'Esa actividad no existe.');
    }
    redirigir($volver);
}

// --- LISTAR con filtros opcionales (consulta preparada armada con condiciones fijas) ---
$sql = 'SELECT a.id_actividad, a.titulo, a.categoria, a.duracion, a.descripcion,
               (SELECT COUNT(*) FROM actividad_realizada r
                WHERE r.id_actividad = a.id_actividad AND r.id_usuario = :usuario) AS veces
        FROM actividad a WHERE 1 = 1';
$datos = [':usuario' => $idUsuario];
if ($categoria !== '') {
    $sql .= ' AND a.categoria = :categoria';
    $datos[':categoria'] = $categoria;
}
if ($duracion > 0) {
    $sql .= ' AND a.duracion = :duracion';
    $datos[':duracion'] = $duracion;
}
$sql .= ' ORDER BY a.duracion, a.titulo';
$consulta = $pdo->prepare($sql);
$consulta->execute($datos);
$actividades = $consulta->fetchAll();

// Últimas actividades realizadas por la persona
$reciente = $pdo->prepare('SELECT a.titulo, r.fecha FROM actividad_realizada r
                           JOIN actividad a ON a.id_actividad = r.id_actividad
                           WHERE r.id_usuario = :u ORDER BY r.fecha DESC, r.id_realizada DESC LIMIT 5');
$reciente->execute([':u' => $idUsuario]);
$realizadas = $reciente->fetchAll();

$tituloPagina = 'Actividades';
$modo = 'app';
$paginaActiva = 'actividades';
require __DIR__ . '/includes/cabecera.php';
?>
      <p class="mc-eyebrow mb-1">Actividades</p>
      <h1 class="mc-title mb-2" style="font-size:32px;">Elige algo para ti hoy</h1>
      <p class="mc-subtitle mb-4" style="font-size:16px;">Ejercicios cortos de respiración, mindfulness y journaling.</p>

      <!-- Filtros -->
      <form method="get" action="actividades.php" class="mc-card-soft p-3 mb-4 d-flex flex-wrap gap-3 align-items-end">
        <div>
          <label class="mc-label mb-1" for="categoria">Categoría</label>
          <select class="form-select mc-input" id="categoria" name="categoria" style="height:46px;min-width:200px;">
            <option value="">Todas</option>
            <?php foreach (CATEGORIAS as $cat): ?>
              <option value="<?= e($cat) ?>" <?= $cat === $categoria ? 'selected' : '' ?>><?= e($cat) ?></option>
            <?php endforeach; ?>
          </select>
        </div>
        <div>
          <label class="mc-label mb-1" for="duracion">Duración</label>
          <select class="form-select mc-input" id="duracion" name="duracion" style="height:46px;min-width:160px;">
            <option value="">Cualquiera</option>
            <?php foreach (DURACIONES as $min): ?>
              <option value="<?= $min ?>" <?= $min === $duracion ? 'selected' : '' ?>><?= $min ?> min</option>
            <?php endforeach; ?>
          </select>
        </div>
        <button type="submit" class="btn-mc px-4" style="height:46px;">Filtrar</button>
        <?php if ($categoria !== '' || $duracion > 0): ?>
          <a href="actividades.php" class="btn-mc-outline px-4" style="height:46px;">Quitar filtros</a>
        <?php endif; ?>
      </form>

      <?php if (!$actividades): ?>
        <div class="mc-card-soft p-4 mc-subtitle">No hay actividades con esos filtros.</div>
      <?php endif; ?>
      <div class="row g-4 mb-5">
        <?php foreach ($actividades as $act): ?>
        <div class="col-12 col-md-6 col-xl-4">
          <div class="mc-card-soft p-4 h-100 d-flex flex-column gap-2">
            <div class="d-flex justify-content-between align-items-center">
              <span class="mc-chip" style="<?= e(estilo_categoria($act['categoria'])) ?>"><?= e($act['categoria']) ?></span>
              <span class="mc-subtitle" style="font-size:14px;font-weight:700;"><?= (int) $act['duracion'] ?> min</span>
            </div>
            <h2 class="mb-0" style="font-size:18px;font-weight:800;color:#1e3a4e;"><?= e($act['titulo']) ?></h2>
            <p class="mc-subtitle mb-2" style="font-size:14.5px;"><?= e($act['descripcion']) ?></p>
            <form method="post" action="<?= e($volver) ?>" class="mt-auto">
              <?= csrf_campo() ?>
              <input type="hidden" name="id_actividad" value="<?= (int) $act['id_actividad'] ?>">
              <button type="submit" class="btn-mc-soft w-100 py-2">Marcar como realizada</button>
            </form>
            <?php if ((int) $act['veces'] > 0): ?>
              <span style="font-size:13px;color:#2f7a48;font-weight:700;">Realizada <?= (int) $act['veces'] ?> <?= (int) $act['veces'] === 1 ? 'vez' : 'veces' ?></span>
            <?php endif; ?>
          </div>
        </div>
        <?php endforeach; ?>
      </div>

      <h2 class="mc-title mb-3" style="font-size:20px;">Realizadas recientemente</h2>
      <?php if (!$realizadas): ?>
        <p class="mc-subtitle">Cuando marques una actividad aparecerá aquí.</p>
      <?php else: ?>
        <ul class="list-unstyled d-flex flex-column gap-2">
          <?php foreach ($realizadas as $fila): ?>
            <li class="mc-card-soft px-4 py-3 d-flex justify-content-between" style="border-radius:14px;">
              <span class="fw-bold"><?= e($fila['titulo']) ?></span>
              <span class="mc-subtitle"><?= e(fecha_corta($fila['fecha'])) ?></span>
            </li>
          <?php endforeach; ?>
        </ul>
      <?php endif; ?>
<?php require __DIR__ . '/includes/pie.php'; ?>

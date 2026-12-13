<?php
/* Inicio (landing): presenta MindCare y lleva a registro, login y tutorial. */
require_once __DIR__ . '/includes/funciones.php';

$tituloPagina = 'Tu entrenador emocional diario';
$modo = 'publico';
require __DIR__ . '/includes/cabecera.php';
?>
  <section class="mc-landing-hero">
    <div class="container">
      <div class="row align-items-center g-5">
        <div class="col-12 col-lg-7">
          <p class="mc-eyebrow mb-2">Bienestar emocional · versión web</p>
          <h1 class="mc-title mb-3">Tu entrenador emocional diario</h1>
          <p class="mc-subtitle mb-4" style="font-size:18px;">
            Registra cómo te sientes, escribe en tu diario y practica pequeñas actividades
            de respiración, mindfulness y journaling. Un minuto al día para cuidarte.
          </p>
          <div class="d-flex flex-wrap gap-3">
            <a href="registro.php" class="btn-mc px-4">Crear mi espacio</a>
            <a href="login.php" class="btn-mc-outline px-4">Ya tengo cuenta</a>
          </div>
        </div>
        <div class="col-12 col-lg-5 text-center">
          <div class="mc-card p-5">
            <img src="img/logo-mindcare.png" alt="Logo de MindCare" style="width:180px;height:180px;object-fit:contain;">
            <p class="mc-title mt-3 mb-0" style="font-size:24px;">MindCare</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="pb-5">
    <div class="container">
      <h2 class="mc-title mb-4" style="font-size:24px;">¿Qué puedes hacer?</h2>
      <div class="row g-4">
        <div class="col-12 col-md-6 col-lg-3">
          <div class="mc-card-soft p-4 h-100">
            <span class="mc-chip" style="color:#2f6d94;background:#e7f0f5;">Evaluación</span>
            <h3 class="mt-3" style="font-size:18px;font-weight:800;">Mide tu día</h3>
            <p class="mc-subtitle mb-0" style="font-size:14.5px;">Ánimo, ansiedad y estrés en una escala de 0 a 10.</p>
          </div>
        </div>
        <div class="col-12 col-md-6 col-lg-3">
          <div class="mc-card-soft p-4 h-100">
            <span class="mc-chip" style="color:#b5822c;background:#f7f0e2;">Diario</span>
            <h3 class="mt-3" style="font-size:18px;font-weight:800;">Escribe lo que sientes</h3>
            <p class="mc-subtitle mb-0" style="font-size:14.5px;">Crea, edita y elimina tus entradas cuando quieras.</p>
          </div>
        </div>
        <div class="col-12 col-md-6 col-lg-3">
          <div class="mc-card-soft p-4 h-100">
            <span class="mc-chip" style="color:#5aa07f;background:#e8f2ec;">Actividades</span>
            <h3 class="mt-3" style="font-size:18px;font-weight:800;">Practica y relaja</h3>
            <p class="mc-subtitle mb-0" style="font-size:14.5px;">Ejercicios cortos filtrados por categoría y duración.</p>
          </div>
        </div>
        <div class="col-12 col-md-6 col-lg-3">
          <div class="mc-card-soft p-4 h-100">
            <span class="mc-chip" style="color:#8a6fc0;background:#efeaf7;">Recomendaciones</span>
            <h3 class="mt-3" style="font-size:18px;font-weight:800;">Ayuda a tu medida</h3>
            <p class="mc-subtitle mb-0" style="font-size:14.5px;">Sugerencias según cómo registraste tu día.</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <footer class="mc-pie">
    <div class="container d-flex flex-wrap justify-content-between gap-2">
      <span>MindCare · Proyecto SENA, Análisis y Desarrollo de Software, ficha 3235908.</span>
      <a href="tutorial.php">Ver el tutorial del proyecto</a>
    </div>
  </footer>
<?php require __DIR__ . '/includes/pie.php'; ?>

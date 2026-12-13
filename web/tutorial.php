<?php
/*
 * Tutorial del proyecto MindCare (AA4-EV01).
 * Muestra: título, lista numerada de conceptos con enlaces internos (anclas),
 * una imagen (el logo), la descripción del proyecto y enlaces a otras páginas.
 */
require_once __DIR__ . '/includes/funciones.php';

$tituloPagina = 'Tutorial del proyecto';
$modo = 'publico';
require __DIR__ . '/includes/cabecera.php';
?>
  <main class="container mc-tutorial py-5" style="max-width:900px;">

    <!-- ===== Título y descripción del proyecto ===== -->
    <header class="mb-5" id="inicio-tutorial">
      <p class="mc-eyebrow mb-2">Tutorial del proyecto</p>
      <h1 class="mc-title mb-3" style="font-size:40px;">Cómo está hecho MindCare</h1>
      <div class="row align-items-center g-4">
        <div class="col-12 col-md-4 text-center">
          <img src="img/logo-mindcare.png" alt="Logo de MindCare: una ola azul en espiral" width="200" height="200"
               style="object-fit:contain;max-width:100%;height:auto;">
        </div>
        <div class="col-12 col-md-8">
          <p style="font-size:17px;line-height:1.7;">
            <strong>MindCare</strong> es una aplicación web de bienestar emocional. La persona se registra,
            inicia sesión y cada día puede medir su ánimo, ansiedad y estrés de 0 a 10, escribir en su
            diario, practicar actividades cortas y recibir recomendaciones.
          </p>
          <p class="mc-subtitle mb-0">
            Este tutorial recorre, paso a paso, las tecnologías que se usaron para construirla.
            Es el proyecto de Análisis y Desarrollo de Software del SENA (ficha 3235908).
          </p>
        </div>
      </div>
    </header>

    <!-- ===== Lista de conceptos con enlaces a las secciones de esta misma página ===== -->
    <nav class="mc-card-soft p-4 mb-5" id="contenido" aria-label="Contenido del tutorial">
      <h2 class="mc-title mb-3" style="font-size:22px;">Contenido del tutorial</h2>
      <ol class="mb-0" style="line-height:2;font-size:17px;">
        <li><a href="#html">HTML: la estructura de las páginas</a></li>
        <li><a href="#css">CSS: el diseño y la paleta</a></li>
        <li><a href="#javascript">JavaScript: la interacción</a></li>
        <li><a href="#php">PHP: la lógica del servidor</a></li>
        <li><a href="#mysql">MySQL: la base de datos</a></li>
        <li><a href="#paginas">Recorrido por las páginas</a></li>
      </ol>
    </nav>

    <!-- ===== 1. HTML ===== -->
    <section class="mb-5" aria-labelledby="html">
      <h2 class="mc-title" id="html" style="font-size:26px;">1. HTML: la estructura de las páginas</h2>
      <p>HTML es el lenguaje que define qué hay en cada página: títulos, párrafos, listas, formularios y enlaces.
         En MindCare se usan etiquetas semánticas para que el contenido se entienda bien:</p>
      <ul>
        <li><code>&lt;header&gt;</code>, <code>&lt;nav&gt;</code>, <code>&lt;main&gt;</code>, <code>&lt;section&gt;</code> y <code>&lt;footer&gt;</code> organizan cada pantalla.</li>
        <li><code>&lt;form&gt;</code>, <code>&lt;input&gt;</code>, <code>&lt;textarea&gt;</code> y <code>&lt;button&gt;</code> forman el registro, el inicio de sesión, la evaluación y el diario.</li>
        <li><code>&lt;table&gt;</code> muestra el historial de evaluaciones.</li>
        <li><code>&lt;ol&gt;</code> y <code>&lt;ul&gt;</code> crean listas, como este mismo contenido.</li>
        <li><code>&lt;a&gt;</code> conecta páginas y secciones; <code>&lt;img&gt;</code> muestra el logo.</li>
      </ul>
      <p class="mb-1">Un campo de formulario de MindCare:</p>
      <pre class="mc-codigo"><code>&lt;label for="correo"&gt;Correo electrónico&lt;/label&gt;
&lt;input type="email" id="correo" name="correo" required&gt;</code></pre>
      <a href="#contenido">&uarr; Volver al contenido</a>
    </section>

    <!-- ===== 2. CSS ===== -->
    <section class="mb-5" aria-labelledby="css">
      <h2 class="mc-title" id="css" style="font-size:26px;">2. CSS: el diseño y la paleta</h2>
      <p>CSS da color, tamaño y forma a las páginas. MindCare usa <strong>Bootstrap 5</strong> como base
         (rejilla, modal y formularios) y el archivo <code>css/estilos.css</code> con su propia paleta de
         variables:</p>
      <pre class="mc-codigo"><code>:root {
  --mc-fondo:    #eef2f4;  /* fondo */
  --mc-texto:    #1e3a4e;  /* títulos */
  --mc-primario: #2f6d94;  /* botones */
  --mc-alerta:   #c74b42;  /* errores */
}</code></pre>
      <p>La fuente es Manrope, los botones y campos tienen esquinas redondeadas y el menú lateral pasa
         arriba en pantallas pequeñas (diseño adaptable).</p>
      <a href="#contenido">&uarr; Volver al contenido</a>
    </section>

    <!-- ===== 3. JavaScript ===== -->
    <section class="mb-5" aria-labelledby="javascript">
      <h2 class="mc-title" id="javascript" style="font-size:26px;">3. JavaScript: la interacción</h2>
      <p>JavaScript corre en el navegador. En la carpeta <code>js/</code> hay cuatro archivos propios:</p>
      <ul>
        <li><code>validacion.js</code>: revisa los formularios antes de enviarlos y muestra el error bajo cada campo.</li>
        <li><code>deslizadores.js</code>: muestra el número (0 a 10) mientras se mueve cada deslizador de la evaluación.</li>
        <li><code>menu-lateral.js</code>: abre y cierra el menú en el celular.</li>
        <li><code>confirmar-eliminar.js</code>: pasa los datos al modal de Bootstrap que pide confirmar antes de borrar una entrada del diario.</li>
      </ul>
      <a href="#contenido">&uarr; Volver al contenido</a>
    </section>

    <!-- ===== 4. PHP ===== -->
    <section class="mb-5" aria-labelledby="php">
      <h2 class="mc-title" id="php" style="font-size:26px;">4. PHP: la lógica del servidor</h2>
      <p>PHP se ejecuta en el servidor (Apache de XAMPP) y genera el HTML final. En MindCare se encarga de:</p>
      <ul>
        <li><strong>Sesiones</strong>: <code>$_SESSION</code> recuerda quién inició sesión.</li>
        <li><strong>Contraseñas seguras</strong>: <code>password_hash()</code> al registrar y <code>password_verify()</code> al entrar; nunca se guarda el texto plano.</li>
        <li><strong>Consultas preparadas con PDO</strong>: los datos del usuario nunca se pegan dentro del SQL.</li>
        <li><strong>CRUD del diario</strong>: crear, listar, editar y eliminar entradas.</li>
        <li><strong>Validación</strong>: cada dato se vuelve a revisar en el servidor, aunque JavaScript ya lo haya revisado.</li>
      </ul>
      <pre class="mc-codigo"><code>$consulta = $pdo-&gt;prepare('SELECT * FROM usuario WHERE correo = :correo');
$consulta-&gt;execute([':correo' =&gt; $correo]);</code></pre>
      <a href="#contenido">&uarr; Volver al contenido</a>
    </section>

    <!-- ===== 5. MySQL ===== -->
    <section class="mb-5" aria-labelledby="mysql">
      <h2 class="mc-title" id="mysql" style="font-size:26px;">5. MySQL: la base de datos</h2>
      <p>Los datos viven en la base <code>mindcare</code>, con 6 tablas relacionadas por llaves foráneas:</p>
      <ol>
        <li><code>usuario</code>: las personas registradas.</li>
        <li><code>evaluacion</code>: ánimo, ansiedad y estrés (0 a 10) de cada día.</li>
        <li><code>actividad</code>: el catálogo de ejercicios.</li>
        <li><code>actividad_realizada</code>: qué actividad hizo cada persona y cuándo.</li>
        <li><code>entrada_diario</code>: las entradas del diario emocional.</li>
        <li><code>recomendacion</code>: sugerencias con su motivo.</li>
      </ol>
      <p class="mb-1">El script <code>sql/mindcare.sql</code> crea todo y se importa desde MySQL Workbench o phpMyAdmin.</p>
      <a href="#contenido">&uarr; Volver al contenido</a>
    </section>

    <!-- ===== 6. Enlaces a otras páginas ===== -->
    <section class="mb-5" aria-labelledby="paginas">
      <h2 class="mc-title" id="paginas" style="font-size:26px;">6. Recorrido por las páginas</h2>
      <p>Estas son las páginas del proyecto (algunas piden iniciar sesión):</p>
      <ul class="d-flex flex-column gap-1">
        <li><a href="index.php">Inicio</a>: presentación de MindCare.</li>
        <li><a href="registro.php">Registro</a> y <a href="login.php">Inicio de sesión</a>.</li>
        <li><a href="panel.php">Panel</a>: resumen de los últimos 7 días.</li>
        <li><a href="evaluacion.php">Evaluación diaria</a>: crear y listar.</li>
        <li><a href="diario.php">Diario emocional</a>: crear, listar, editar y eliminar.</li>
        <li><a href="actividades.php">Actividades</a>: filtros y marcar como realizada.</li>
        <li><a href="recomendaciones.php">Recomendaciones</a>.</li>
        <li><a href="perfil.php">Perfil</a>: ver y editar tus datos.</li>
      </ul>
      <a href="#inicio-tutorial">&uarr; Volver al inicio del tutorial</a>
    </section>
  </main>
<?php require __DIR__ . '/includes/pie.php'; ?>

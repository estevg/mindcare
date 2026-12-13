<?php
/* Pie común: cierra las etiquetas abiertas por cabecera.php y carga los scripts. */
$modo = $modo ?? 'publico';
?>
<?php if ($modo === 'app'): ?>
    </main>
  </div>
<?php endif; ?>
  <!-- Bootstrap (modal, comportamiento) + JavaScript propio de MindCare -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
  <script src="js/validacion.js"></script>
  <script src="js/deslizadores.js"></script>
  <script src="js/menu-lateral.js"></script>
  <script src="js/confirmar-eliminar.js"></script>
</body>
</html>

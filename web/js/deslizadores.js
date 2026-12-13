/*
 * MindCare · Deslizadores 0-10.
 * Cada <input type="range" data-salida="idDelOutput"> actualiza el número
 * visible mientras la persona mueve el control.
 */
(function () {
  'use strict';
  document.querySelectorAll('input[type=range][data-salida]').forEach(function (deslizador) {
    var salida = document.getElementById(deslizador.dataset.salida);
    if (!salida) { return; }
    function actualizar() { salida.textContent = deslizador.value; }
    deslizador.addEventListener('input', actualizar);
    actualizar(); // valor inicial
  });
})();

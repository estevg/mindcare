/*
 * MindCare · Menú lateral.
 * En pantallas pequeñas el menú se pliega; el botón "Menú" lo abre y lo cierra.
 * (En escritorio el menú siempre está visible y el botón no se muestra.)
 */
(function () {
  'use strict';
  var menu = document.getElementById('menuLateral');
  var boton = document.getElementById('botonMenu');
  if (!menu || !boton) { return; }

  boton.addEventListener('click', function () {
    var abierto = menu.classList.toggle('abierto');
    boton.setAttribute('aria-expanded', abierto ? 'true' : 'false');
  });
})();

/*
 * MindCare · Confirmación antes de eliminar (sin alert ni confirm del navegador).
 * Usa un modal de Bootstrap (#modalEliminar). Cada botón "Eliminar" lleva
 *   data-bs-toggle="modal" data-bs-target="#modalEliminar"
 *   data-id="..."  data-resumen="texto corto de lo que se va a borrar"
 * Al abrirse el modal copiamos esos datos al formulario que hace el POST.
 */
(function () {
  'use strict';
  var modal = document.getElementById('modalEliminar');
  if (!modal) { return; }

  modal.addEventListener('show.bs.modal', function (evento) {
    var boton = evento.relatedTarget; // el botón que abrió el modal
    if (!boton) { return; }
    modal.querySelector('input[name="id"]').value = boton.dataset.id || '';
    modal.querySelector('#resumenEliminar').textContent = boton.dataset.resumen || '';
  });
})();

/*
 * MindCare · Validación de formularios en el cliente.
 * Se activa en todo <form data-validar>. Reglas por atributos del campo:
 *   required          obligatorio
 *   type="email"      formato de correo
 *   minlength         largo mínimo
 *   data-patron       expresión regular que debe cumplir (con data-mensaje)
 *   data-igual-a      id de otro campo que debe tener el mismo valor
 *   data-no-futura    la fecha no puede ser posterior a hoy
 * La validación del servidor (PHP) sigue existiendo: esta solo ahorra un viaje.
 */
(function () {
  'use strict';

  // Devuelve el mensaje de error de un campo, o '' si está bien.
  function mensajeError(campo) {
    var valor = campo.value.trim();

    if (campo.required && valor === '') {
      return 'Este campo es obligatorio.';
    }
    if (valor === '') {
      return ''; // opcional y vacío: no hay nada más que revisar
    }
    if (campo.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(valor)) {
      return 'Escribe un correo válido, por ejemplo nombre@correo.com.';
    }
    if (campo.minLength > 0 && valor.length < campo.minLength) {
      return 'Debe tener al menos ' + campo.minLength + ' caracteres.';
    }
    if (campo.dataset.patron && !new RegExp(campo.dataset.patron).test(valor)) {
      return campo.dataset.mensaje || 'El formato no es válido.';
    }
    if (campo.dataset.igualA) {
      var otro = document.getElementById(campo.dataset.igualA);
      if (otro && otro.value !== campo.value) {
        return 'Las contraseñas no coinciden.';
      }
    }
    if (campo.dataset.noFutura !== undefined && valor > new Date().toISOString().slice(0, 10)) {
      return 'La fecha no puede ser futura.';
    }
    return '';
  }

  // Muestra u oculta el error debajo del campo (clases de Bootstrap).
  function mostrarError(campo, mensaje) {
    var aviso = campo.parentNode.querySelector('.invalid-feedback[data-de="' + campo.id + '"]');
    if (mensaje) {
      campo.classList.add('is-invalid');
      if (!aviso) {
        aviso = document.createElement('div');
        aviso.className = 'invalid-feedback';
        aviso.dataset.de = campo.id;
        campo.insertAdjacentElement('afterend', aviso);
      }
      aviso.textContent = mensaje;
    } else {
      campo.classList.remove('is-invalid');
      if (aviso) { aviso.remove(); }
    }
  }

  document.querySelectorAll('form[data-validar]').forEach(function (formulario) {
    formulario.setAttribute('novalidate', 'novalidate'); // usamos nuestros mensajes

    var campos = formulario.querySelectorAll('input:not([type=hidden]):not([type=radio]):not([type=range]), textarea, select');

    // Revisa cada campo al salir de él.
    campos.forEach(function (campo) {
      campo.addEventListener('blur', function () { mostrarError(campo, mensajeError(campo)); });
      campo.addEventListener('input', function () {
        if (campo.classList.contains('is-invalid')) { mostrarError(campo, mensajeError(campo)); }
      });
    });

    // Al enviar: si hay errores, se cancela el envío y se enfoca el primero.
    formulario.addEventListener('submit', function (evento) {
      var primero = null;
      campos.forEach(function (campo) {
        var mensaje = mensajeError(campo);
        mostrarError(campo, mensaje);
        if (mensaje && !primero) { primero = campo; }
      });

      // Los radios obligatorios (emoción del diario) se revisan como grupo.
      var grupos = {};
      formulario.querySelectorAll('input[type=radio][required]').forEach(function (r) { grupos[r.name] = r; });
      Object.keys(grupos).forEach(function (nombre) {
        var marcado = formulario.querySelector('input[type=radio][name="' + nombre + '"]:checked');
        var contenedor = formulario.querySelector('[data-grupo="' + nombre + '"]');
        if (contenedor) {
          var aviso = contenedor.parentNode.querySelector('.mc-error-grupo');
          if (!marcado) {
            if (!aviso) {
              aviso = document.createElement('div');
              aviso.className = 'invalid-feedback d-block mc-error-grupo';
              aviso.textContent = 'Elige una opción.';
              contenedor.insertAdjacentElement('afterend', aviso);
            }
            if (!primero) { primero = grupos[nombre]; }
          } else if (aviso) {
            aviso.remove();
          }
        }
      });

      if (primero) {
        evento.preventDefault();
        primero.focus();
      }
    });
  });
})();

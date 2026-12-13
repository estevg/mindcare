/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: Encabezado
 *
 * Qué hace: barra superior con el logo, el nombre de la app, el nombre de la
 * persona que inició sesión y el botón para cerrar sesión.
 * Props:
 *  - usuario: objeto {nombres, apellidos, correo} de la sesión.
 *  - onCerrarSesion: función que se llama al pulsar "Cerrar sesión".
 * Por qué existe: es la marca visible en todas las pantallas y el único lugar
 * donde se termina la sesión.
 */
export default function Encabezado({ usuario, onCerrarSesion }) {
  return (
    <header className="mc-encabezado">
      <div className="mc-brand">
        <img src="/logo-mindcare.png" alt="" width="40" height="40" />
        <span>MindCare</span>
      </div>
      <div className="mc-encabezado-usuario">
        <span className="mc-encabezado-nombre">{usuario.nombres}</span>
        <button type="button" className="btn-mc-outline btn-pequeno" onClick={onCerrarSesion}>
          Cerrar sesión
        </button>
      </div>
    </header>
  );
}

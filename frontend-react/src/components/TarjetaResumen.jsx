/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Componente: TarjetaResumen
 *
 * Qué hace: calcula y muestra el promedio de ánimo, ansiedad y estrés de los
 * últimos registros (por defecto los 7 más recientes).
 * Props:
 *  - evaluaciones: lista de evaluaciones tal como las entrega la API
 *    (la más reciente primero).
 *  - cantidad (opcional): cuántos registros entran en el promedio.
 * Por qué existe: da una lectura rápida de cómo ha estado la persona sin
 * leer la tabla completa.
 */
const INDICADORES = [
  { campo: "animo", texto: "Ánimo" },
  { campo: "ansiedad", texto: "Ansiedad" },
  { campo: "estres", texto: "Estrés" },
];

function promedio(lista, campo) {
  const suma = lista.reduce((total, item) => total + item[campo], 0);
  return (suma / lista.length).toFixed(1);
}

export default function TarjetaResumen({ evaluaciones, cantidad = 7 }) {
  const recientes = evaluaciones.slice(0, cantidad);

  return (
    <section className="mc-hero" aria-label="Resumen de tus últimos registros">
      <p className="mc-eyebrow-claro">Resumen</p>
      {recientes.length === 0 ? (
        <p className="mc-hero-vacio">Aún no tienes evaluaciones. Registra la primera en la pestaña Evaluación.</p>
      ) : (
        <>
          <p className="mc-hero-sub">
            Promedio de tus últimos {recientes.length} {recientes.length === 1 ? "registro" : "registros"}
          </p>
          <div className="mc-hero-cifras">
            {INDICADORES.map(({ campo, texto }) => (
              <div key={campo} className="mc-hero-cifra">
                <strong>{promedio(recientes, campo)}</strong>
                <span>{texto}</span>
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

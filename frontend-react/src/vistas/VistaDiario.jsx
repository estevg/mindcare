/**
 * Proyecto MindCare · Autor: Esteban David Vega Iriarte · Ficha 3235908
 * Vista: VistaDiario
 *
 * Qué hace: CRUD del diario emocional. Crea entradas, las lista, permite
 * editarlas (el formulario cambia a modo edición) y eliminarlas con confirmación.
 * Props: ninguna.
 * Por qué existe: junta formulario y lista y guarda cuál entrada se edita.
 */
import { useCallback, useEffect, useState } from "react";
import Alerta from "../components/Alerta.jsx";
import Cargando from "../components/Cargando.jsx";
import FormularioEntradaDiario from "../components/FormularioEntradaDiario.jsx";
import ListaDiario from "../components/ListaDiario.jsx";
import { api } from "../services/api.js";

export default function VistaDiario() {
  const [entradas, setEntradas] = useState(null);
  const [editando, setEditando] = useState(null);
  const [error, setError] = useState("");
  const [exito, setExito] = useState("");

  // Recarga la lista desde la API (se usa después de guardar o eliminar)
  const cargar = useCallback(async () => {
    try {
      const datos = await api.listarDiario();
      setEntradas(datos.entradas);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  // Carga inicial al abrir la vista
  useEffect(() => {
    let activo = true;
    api
      .listarDiario()
      .then((datos) => activo && setEntradas(datos.entradas))
      .catch((e) => activo && setError(e.message));
    return () => {
      activo = false;
    };
  }, []);

  async function guardar(datos) {
    setExito("");
    const respuesta = editando
      ? await api.actualizarEntrada(editando.id, datos)
      : await api.crearEntrada(datos);
    setExito(respuesta.mensaje);
    setEditando(null);
    await cargar();
  }

  async function eliminar(id) {
    setError("");
    setExito("");
    try {
      const respuesta = await api.eliminarEntrada(id);
      setExito(respuesta.mensaje);
      if (editando?.id === id) setEditando(null);
      await cargar();
    } catch (e) {
      setError(e.message);
    }
  }

  function editar(entrada) {
    setExito("");
    setEditando(entrada);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <div className="mc-seccion">
      <h1 className="mc-title">Diario emocional</h1>
      <Alerta tipo="exito" onCerrar={() => setExito("")}>{exito}</Alerta>
      <Alerta onCerrar={() => setError("")}>{error}</Alerta>
      <FormularioEntradaDiario
        key={editando?.id ?? "nueva"}
        entradaInicial={editando}
        onEnviar={guardar}
        onCancelar={() => setEditando(null)}
      />
      <h2 className="mc-title-2">Tus entradas</h2>
      {entradas ? (
        <ListaDiario entradas={entradas} onEditar={editar} onEliminar={eliminar} />
      ) : (
        !error && <Cargando />
      )}
    </div>
  );
}

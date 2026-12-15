import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSession } from "@/entities/session";
import { UserAccountMenu } from "@/features/auth/user-menu";
import {
  createLibreta,
  createSolicitante,
  getGrupos,
  getLibretas,
  getSolicitantesSinLibreta,
  getTiposLibreta,
  libretaKeys,
  setLibretaEstado,
} from "@/entities/libreta";
import logo from "@/shared/assets/logo.png";
import { useDebouncedValue, formatDate } from "@/shared/lib";
import { Button, EmptyState, Field, Modal, Pagination, QueryState } from "@/shared/ui";
import "./RegistradorPage.css";

const NUEVO_SOLICITANTE = {
  primer_nombre: "", segundo_nombre: "", apellido_paterno: "", apellido_materno: "",
  grupo_sanguineo: "", estatura: "", edad: "", peso: "",
};

export function RegistradorPage() {
  const client = useQueryClient();
  const { user } = useSession();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [modalAbierto, setModalAbierto] = useState(false);
  const [agregarSolicitante, setAgregarSolicitante] = useState(false);
  const [busqueda, setBusqueda] = useState("");
  const debouncedBusqueda = useDebouncedValue(busqueda);
  const [solicitanteId, setSolicitanteId] = useState("");
  const [grupoId, setGrupoId] = useState("");
  const [tipoLibretaId, setTipoLibretaId] = useState("");
  const [nuevo, setNuevo] = useState(NUEVO_SOLICITANTE);
  const [errorFormulario, setErrorFormulario] = useState("");

  const libretasQuery = useQuery({
    queryKey: libretaKeys.list("registrador", page, pageSize),
    queryFn: ({ signal }) => getLibretas({ page, pageSize, signal }),
    placeholderData: (previous) => previous,
  });
  const solicitantesQuery = useQuery({
    queryKey: libretaKeys.solicitantes(debouncedBusqueda, 1),
    queryFn: ({ signal }) => getSolicitantesSinLibreta({ search: debouncedBusqueda, page: 1, signal }),
    enabled: modalAbierto && !agregarSolicitante,
  });
  const gruposQuery = useQuery({
    queryKey: libretaKeys.grupos,
    queryFn: ({ signal }) => getGrupos({ signal }),
    enabled: modalAbierto,
  });
  const tiposQuery = useQuery({
    queryKey: libretaKeys.tipos,
    queryFn: ({ signal }) => getTiposLibreta({ signal }),
    enabled: modalAbierto,
  });
  const crearLibretaMutation = useMutation({
    mutationFn: createLibreta,
    onSuccess: async () => {
      await Promise.all([
        client.invalidateQueries({ queryKey: libretaKeys.all }),
        client.invalidateQueries({ queryKey: ["flask", "solicitantes-sin-libreta"] }),
      ]);
      cerrarModal();
    },
  });
  const crearSolicitanteMutation = useMutation({
    mutationFn: createSolicitante,
    onSuccess: async (creado) => {
      setSolicitanteId(String(creado.id));
      setAgregarSolicitante(false);
      setBusqueda(`${nuevo.primer_nombre} ${nuevo.apellido_paterno}`.trim());
      setNuevo(NUEVO_SOLICITANTE);
      await client.invalidateQueries({ queryKey: ["flask", "solicitantes-sin-libreta"] });
    },
  });
  const enviarMutation = useMutation({
    mutationFn: ({ id }) => setLibretaEstado(id, "enviado"),
    onSuccess: () => client.invalidateQueries({ queryKey: libretaKeys.all }),
  });

  function abrirModal() {
    setModalAbierto(true);
    setAgregarSolicitante(false);
    setBusqueda("");
    setSolicitanteId("");
    setGrupoId("");
    setTipoLibretaId("");
    setErrorFormulario("");
  }

  function cerrarModal() {
    setModalAbierto(false);
    setAgregarSolicitante(false);
    setErrorFormulario("");
  }

  async function guardarSolicitante(event) {
    event.preventDefault();
    setErrorFormulario("");
    try {
      if (!grupoId) throw new Error("Selecciona el grupo del solicitante.");
      await crearSolicitanteMutation.mutateAsync({
        ...nuevo,
        segundo_nombre: nuevo.segundo_nombre || "",
        edad: Number(nuevo.edad),
        peso: Number(nuevo.peso),
        grupo_id: Number(grupoId),
      });
    } catch (error) {
      setErrorFormulario(error.message || "No se pudo guardar el solicitante.");
    }
  }

  async function registrar(event) {
    event.preventDefault();
    setErrorFormulario("");
    if (!solicitanteId || !grupoId || !tipoLibretaId) {
      setErrorFormulario("Selecciona solicitante, grupo y tipo de libreta.");
      return;
    }
    try {
      await crearLibretaMutation.mutateAsync({
        solicitante_id: Number(solicitanteId),
        grupo_id: Number(grupoId),
        tipo_libreta_id: Number(tipoLibretaId),
      });
    } catch (error) {
      setErrorFormulario(error.message || "No se pudo registrar la libreta.");
    }
  }

  const grupos = gruposQuery.data ?? [];
  const solicitantes = solicitantesQuery.data?.results ?? [];
  const rows = libretasQuery.data?.results ?? [];

  return (
    <div className="registrador-page">
      <header className="registrador-topbar">
        <img src={logo} alt="Escudo de la Octava División" />
        <div className="registrador-topbar__identity"><strong>Libretas</strong><span>Servicio Militar · Registrador</span></div>
        <UserAccountMenu user={user} />
      </header>

      <main className="registrador-content">
        <header className="registrador-heading">
          <div><p className="registrador-eyebrow">Gestión de trámites</p><h1>Libretas</h1><p>Registra nuevas libretas y envíalas para su revisión.</p></div>
          <Button onClick={abrirModal}>＋ Registrar nueva libreta</Button>
        </header>

        <QueryState query={libretasQuery} loadingLabel="Cargando libretas…">
          {rows.length === 0 ? <EmptyState title="Todavía no hay libretas para registrar" /> : (
            <>
              <div className="registrador-table-wrap">
                <table className="registrador-table">
                  <thead><tr><th>Nro</th><th>Apellido y nombres</th><th>Tipo de libreta</th><th>Grupo</th><th>Estado</th><th>Fecha de estado</th><th>Acción</th></tr></thead>
                  <tbody>{rows.map((libreta, index) => (
                    <tr key={libreta.id}>
                      <td>{(page - 1) * pageSize + index + 1}</td>
                      <td>{[libreta.apellido_paterno, libreta.apellido_materno, libreta.primer_nombre, libreta.segundo_nombre].filter(Boolean).join(" ")}</td>
                      <td>{libreta.tipo_libreta}</td><td>{libreta.grupo}</td>
                      <td><span className={`registrador-state registrador-state--${libreta.estado}`}>{libreta.estado}</span></td>
                      <td>{formatDate(libreta.fecha_de_estado)}</td>
                      <td>{libreta.estado === "registrado" ? <Button variant="secondary" loading={enviarMutation.isPending} onClick={() => enviarMutation.mutate({ id: libreta.id })}>Enviar</Button> : <span className="registrador-sent">Enviado</span>}</td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
              <Pagination
                page={page} pageSize={pageSize} count={libretasQuery.data?.count ?? 0}
                onPageChange={setPage} onPageSizeChange={(size) => { setPageSize(size); setPage(1); }}
                disabled={libretasQuery.isFetching}
              />
            </>
          )}
        </QueryState>
      </main>

      <Modal open={modalAbierto} title={agregarSolicitante ? "Agregar solicitante" : "Registrar nueva libreta"} onClose={cerrarModal} footer={null}>
        {agregarSolicitante ? (
          <form className="ui-form" onSubmit={guardarSolicitante}>
            <p className="registrador-modal__intro">Registra los datos de la persona y su información de solicitante. Después podrás usarla para crear la libreta.</p>
            <div className="ui-form__row">
              <Field label="Primer nombre">{(a11y) => <input {...a11y} required value={nuevo.primer_nombre} onChange={(e) => setNuevo({ ...nuevo, primer_nombre: e.target.value })} />}</Field>
              <Field label="Segundo nombre (opcional)">{(a11y) => <input {...a11y} value={nuevo.segundo_nombre} onChange={(e) => setNuevo({ ...nuevo, segundo_nombre: e.target.value })} />}</Field>
            </div>
            <div className="ui-form__row">
              <Field label="Apellido paterno">{(a11y) => <input {...a11y} required value={nuevo.apellido_paterno} onChange={(e) => setNuevo({ ...nuevo, apellido_paterno: e.target.value })} />}</Field>
              <Field label="Apellido materno">{(a11y) => <input {...a11y} required value={nuevo.apellido_materno} onChange={(e) => setNuevo({ ...nuevo, apellido_materno: e.target.value })} />}</Field>
            </div>
            <div className="ui-form__row">
              <Field label="Grupo sanguíneo">{(a11y) => <input {...a11y} required placeholder="O+" value={nuevo.grupo_sanguineo} onChange={(e) => setNuevo({ ...nuevo, grupo_sanguineo: e.target.value })} />}</Field>
              <Field label="Estatura (m)">{(a11y) => <input {...a11y} required placeholder="1.72" value={nuevo.estatura} onChange={(e) => setNuevo({ ...nuevo, estatura: e.target.value })} />}</Field>
            </div>
            <div className="ui-form__row">
              <Field label="Edad">{(a11y) => <input {...a11y} required type="number" min="0" value={nuevo.edad} onChange={(e) => setNuevo({ ...nuevo, edad: e.target.value })} />}</Field>
              <Field label="Peso (kg)">{(a11y) => <input {...a11y} required type="number" min="0" step="0.1" value={nuevo.peso} onChange={(e) => setNuevo({ ...nuevo, peso: e.target.value })} />}</Field>
            </div>
            <Field label="Grupo del solicitante">
              {(a11y) => <select {...a11y} required value={grupoId} onChange={(e) => setGrupoId(e.target.value)}>
                <option value="">Selecciona…</option>{grupos.map((grupo) => <option key={grupo.id} value={grupo.id}>{grupo.nombre}</option>)}
              </select>}
            </Field>
            {errorFormulario && <p className="ui-form__alert" role="alert">{errorFormulario}</p>}
            <div className="registrador-modal__actions"><Button variant="secondary" onClick={() => setAgregarSolicitante(false)}>Volver</Button><Button type="submit" loading={crearSolicitanteMutation.isPending}>Guardar persona solicitante</Button></div>
          </form>
        ) : (
          <form className="ui-form" onSubmit={registrar}>
            <Field label="Buscar solicitante por nombre o apellido">
              {(a11y) => <input {...a11y} value={busqueda} onChange={(e) => { setBusqueda(e.target.value); setSolicitanteId(""); }} placeholder="Busca el nombre aquí; aparecerán resultados similares" />}
            </Field>
            <Field label="Seleccionar solicitante">
              {(a11y) => <select {...a11y} required value={solicitanteId} onChange={(e) => setSolicitanteId(e.target.value)}>
                <option value="">Selecciona…</option>
                {solicitantes.map((persona) => <option key={persona.id} value={persona.id}>
                  {[persona.primer_nombre, persona.segundo_nombre, persona.apellido_paterno, persona.apellido_materno].filter(Boolean).join(" ")}
                </option>)}
              </select>}
            </Field>
            {solicitantesQuery.isFetching && <p className="registrador-help">Buscando en la base de datos…</p>}
            {solicitantesQuery.error && <p className="ui-form__alert" role="alert">No se pudieron buscar solicitantes: {solicitantesQuery.error.message}</p>}
            {!solicitantesQuery.isFetching && !solicitantesQuery.error && solicitantesQuery.data?.count === 0 && (
              <p className="registrador-help" role="status">
                No hay solicitantes disponibles que coincidan. Deben tener solicitante, no estar asociados a un militar y todavía no tener libreta.
              </p>
            )}
            <Button type="button" variant="secondary" onClick={() => setAgregarSolicitante(true)}>＋ Agregar solicitante</Button>
            <div className="ui-form__row">
              <Field label="Seleccionar grupo">
                {(a11y) => <select {...a11y} required value={grupoId} onChange={(e) => setGrupoId(e.target.value)}>
                  <option value="">Selecciona…</option>{grupos.map((grupo) => <option key={grupo.id} value={grupo.id}>{grupo.nombre}</option>)}
                </select>}
              </Field>
              <Field label="Tipo de libreta">
                {(a11y) => <select {...a11y} required value={tipoLibretaId} onChange={(e) => setTipoLibretaId(e.target.value)}>
                  <option value="">Selecciona…</option>{(tiposQuery.data ?? []).map((tipo) => <option key={tipo.id} value={tipo.id}>{tipo.nombre}</option>)}
                </select>}
              </Field>
            </div>
            {errorFormulario && <p className="ui-form__alert" role="alert">{errorFormulario}</p>}
            <div className="registrador-modal__actions"><Button variant="secondary" onClick={cerrarModal}>Cancelar</Button><Button type="submit" loading={crearLibretaMutation.isPending}>Crear libreta</Button></div>
          </form>
        )}
      </Modal>
    </div>
  );
}

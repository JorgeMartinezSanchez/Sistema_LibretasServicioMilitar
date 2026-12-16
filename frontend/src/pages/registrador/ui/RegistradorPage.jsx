import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSession } from "@/entities/session";
import { UserAccountMenu } from "@/features/auth/user-menu";
import {
  LibretaSearchBar,
  createLibreta,
  createSolicitante,
  getLibretas,
  getSolicitantesSinLibreta,
  getTiposLibreta,
  libretaKeys,
  setLibretaEstado,
  updateLibretaContenido,
} from "@/entities/libreta";
import logo from "@/shared/assets/logo.png";
import { useDebouncedValue, formatDate } from "@/shared/lib";
import { Button, EmptyState, Field, Modal, Pagination, QueryState } from "@/shared/ui";
import "./RegistradorPage.css";

const NUEVO_SOLICITANTE = {
  primer_nombre: "", segundo_nombre: "", apellido_paterno: "", apellido_materno: "",
  grupo_sanguineo: "", estatura: "", edad: "", peso: "",
};

const ETIQUETAS_ESTADO = {
  registrado: "Registrado",
  enviado: "Enviado",
  devuelto_para_correccion: "Devuelto para corrección",
};

function SolicitanteFields({ form, onChange }) {
  return (
    <>
      <div className="ui-form__row">
        <Field label="Primer nombre">{(a11y) => <input {...a11y} required maxLength={50} value={form.primer_nombre} onChange={(e) => onChange({ ...form, primer_nombre: e.target.value })} />}</Field>
        <Field label="Segundo nombre (opcional)">{(a11y) => <input {...a11y} maxLength={50} value={form.segundo_nombre} onChange={(e) => onChange({ ...form, segundo_nombre: e.target.value })} />}</Field>
      </div>
      <div className="ui-form__row">
        <Field label="Apellido paterno">{(a11y) => <input {...a11y} required maxLength={50} value={form.apellido_paterno} onChange={(e) => onChange({ ...form, apellido_paterno: e.target.value })} />}</Field>
        <Field label="Apellido materno">{(a11y) => <input {...a11y} required maxLength={50} value={form.apellido_materno} onChange={(e) => onChange({ ...form, apellido_materno: e.target.value })} />}</Field>
      </div>
      <div className="ui-form__row">
        <Field label="Grupo sanguíneo">{(a11y) => <input {...a11y} required maxLength={5} placeholder="O+" value={form.grupo_sanguineo} onChange={(e) => onChange({ ...form, grupo_sanguineo: e.target.value })} />}</Field>
        <Field label="Estatura (m)">{(a11y) => <input {...a11y} required maxLength={10} placeholder="1.72" value={form.estatura} onChange={(e) => onChange({ ...form, estatura: e.target.value })} />}</Field>
      </div>
      <div className="ui-form__row">
        <Field label="Edad">{(a11y) => <input {...a11y} required type="number" min="0" value={form.edad} onChange={(e) => onChange({ ...form, edad: e.target.value })} />}</Field>
        <Field label="Peso (kg)">{(a11y) => <input {...a11y} required type="number" min="0" step="0.1" value={form.peso} onChange={(e) => onChange({ ...form, peso: e.target.value })} />}</Field>
      </div>
    </>
  );
}

export function RegistradorPage() {
  const client = useQueryClient();
  const { user } = useSession();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [search, setSearch] = useState("");
  const [modalAbierto, setModalAbierto] = useState(false);
  const [agregarSolicitante, setAgregarSolicitante] = useState(false);
  const [busqueda, setBusqueda] = useState("");
  const debouncedBusqueda = useDebouncedValue(busqueda);
  const [solicitanteId, setSolicitanteId] = useState("");
  /*const [grupoId, setGrupoId] = useState("");*/
  const [tipoLibretaId, setTipoLibretaId] = useState("");
  const [nuevo, setNuevo] = useState(NUEVO_SOLICITANTE);
  const [errorFormulario, setErrorFormulario] = useState("");
  const [libretaEditando, setLibretaEditando] = useState(null);
  const [edicion, setEdicion] = useState({ ...NUEVO_SOLICITANTE, tipo_libreta_id: "" });
  const [errorEdicion, setErrorEdicion] = useState("");

  const libretasQuery = useQuery({
    queryKey: libretaKeys.list("registrador", page, pageSize, search),
    queryFn: ({ signal }) => getLibretas({ page, pageSize, search, signal }),
    placeholderData: (previous) => previous,
  });
  const solicitantesQuery = useQuery({
    queryKey: libretaKeys.solicitantes(debouncedBusqueda, 1),
    queryFn: ({ signal }) => getSolicitantesSinLibreta({ search: debouncedBusqueda, page: 1, signal }),
    enabled: modalAbierto && !agregarSolicitante,
  });
  /*const gruposQuery = useQuery({
    queryKey: libretaKeys.grupos,
    queryFn: ({ signal }) => getGrupos({ signal }),
    enabled: modalAbierto,
  });*/
  const tiposQuery = useQuery({
    queryKey: libretaKeys.tipos,
    queryFn: ({ signal }) => getTiposLibreta({ signal }),
    enabled: modalAbierto || libretaEditando !== null,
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
  const editarContenidoMutation = useMutation({
    mutationFn: ({ id, data }) => updateLibretaContenido(id, data),
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: libretaKeys.all });
      cerrarEdicion();
    },
  });

  function abrirModal() {
    setModalAbierto(true);
    setAgregarSolicitante(false);
    setBusqueda("");
    setSolicitanteId("");
    setTipoLibretaId("");
    setErrorFormulario("");
  }

  function cerrarModal() {
    setModalAbierto(false);
    setAgregarSolicitante(false);
    setErrorFormulario("");
  }

  function abrirEdicion(libreta) {
    setLibretaEditando(libreta);
    setEdicion({
      primer_nombre: libreta.primer_nombre ?? "",
      segundo_nombre: libreta.segundo_nombre ?? "",
      apellido_paterno: libreta.apellido_paterno ?? "",
      apellido_materno: libreta.apellido_materno ?? "",
      grupo_sanguineo: libreta.grupo_sanguineo ?? "",
      estatura: libreta.estatura ?? "",
      edad: String(libreta.edad ?? ""),
      peso: String(libreta.peso ?? ""),
      tipo_libreta_id: String(libreta.tipo_libreta_id ?? ""),
    });
    setErrorEdicion("");
  }

  function cerrarEdicion() {
    setLibretaEditando(null);
    setErrorEdicion("");
  }

  async function guardarEdicion(event) {
    event.preventDefault();
    if (!libretaEditando) return;
    setErrorEdicion("");
    if (!edicion.tipo_libreta_id) {
      setErrorEdicion("Selecciona un tipo de libreta.");
      return;
    }
    try {
      await editarContenidoMutation.mutateAsync({
        id: libretaEditando.id,
        data: {
          primer_nombre: edicion.primer_nombre,
          segundo_nombre: edicion.segundo_nombre || "",
          apellido_paterno: edicion.apellido_paterno,
          apellido_materno: edicion.apellido_materno,
          grupo_sanguineo: edicion.grupo_sanguineo,
          estatura: edicion.estatura,
          edad: Number(edicion.edad),
          peso: Number(edicion.peso),
          tipo_libreta_id: Number(edicion.tipo_libreta_id),
        },
      });
    } catch (error) {
      setErrorEdicion(error.message || "No se pudo actualizar la libreta.");
    }
  }

  async function guardarSolicitante(event) {
    event.preventDefault();
    setErrorFormulario("");
    try {
      /*if (!grupoId) throw new Error("Selecciona el grupo del solicitante.");*/
      await crearSolicitanteMutation.mutateAsync({
        ...nuevo,
        segundo_nombre: nuevo.segundo_nombre || "",
        edad: Number(nuevo.edad),
        peso: Number(nuevo.peso),
        /*grupo_id: Number(grupoId),*/
      });
    } catch (error) {
      setErrorFormulario(error.message || "No se pudo guardar el solicitante.");
    }
  }

  async function registrar(event) {
    event.preventDefault();
    setErrorFormulario("");
    if (!solicitanteId || !tipoLibretaId) {
      setErrorFormulario("Selecciona solicitante y tipo de libreta.");
      return;
    }
    try {
      await crearLibretaMutation.mutateAsync({
        solicitante_id: Number(solicitanteId),
        tipo_libreta_id: Number(tipoLibretaId),
      });
    } catch (error) {
      setErrorFormulario(error.message || "No se pudo registrar la libreta.");
    }
  }

  /*const grupos = gruposQuery.data ?? [];*/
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

        <LibretaSearchBar
          value={search}
          onChange={(next) => { setSearch(next); setPage(1); }}
          onClear={() => { setSearch(""); setPage(1); }}
          isFetching={libretasQuery.isFetching && !libretasQuery.isPending}
        />

        <QueryState query={libretasQuery} loadingLabel="Cargando libretas…">
          {rows.length === 0 ? (
            <EmptyState
              title={search ? "No hay libretas que coincidan con la búsqueda" : "Todavía no hay libretas para registrar"}
              action={search ? <Button variant="secondary" onClick={() => { setSearch(""); setPage(1); }}>Limpiar búsqueda</Button> : undefined}
            />
          ) : (
            <>
              <div className="registrador-table-wrap">
                <table className="registrador-table">
                  <thead><tr><th>Nro</th><th>Apellido y nombres</th><th>Tipo de libreta</th><th>Grupo</th><th>Estado</th><th>Fecha de estado</th><th>Acción</th></tr></thead>
                  <tbody>{rows.map((libreta, index) => (
                    <tr key={libreta.id}>
                      <td>{(page - 1) * pageSize + index + 1}</td>
                      <td>{[libreta.apellido_paterno, libreta.apellido_materno, libreta.primer_nombre, libreta.segundo_nombre].filter(Boolean).join(" ")}</td>
                      <td>{libreta.tipo_libreta}</td><td>{libreta.grupo}</td>
                      <td><span className={`registrador-state registrador-state--${libreta.estado}`}>{ETIQUETAS_ESTADO[libreta.estado] ?? libreta.estado}</span></td>
                      <td>{formatDate(libreta.fecha_de_estado)}</td>
                      <td>
                        {libreta.estado === "devuelto_para_correccion" ? (
                          <div className="registrador-actions">
                            <Button variant="secondary" onClick={() => abrirEdicion(libreta)}>Editar</Button>
                            <Button
                              variant="secondary"
                              loading={enviarMutation.isPending && enviarMutation.variables?.id === libreta.id}
                              disabled={enviarMutation.isPending}
                              onClick={() => enviarMutation.mutate({ id: libreta.id })}
                            >
                              Enviar
                            </Button>
                          </div>
                        ) : libreta.estado === "registrado" ? (
                          <Button
                            variant="secondary"
                            loading={enviarMutation.isPending && enviarMutation.variables?.id === libreta.id}
                            disabled={enviarMutation.isPending}
                            onClick={() => enviarMutation.mutate({ id: libreta.id })}
                          >
                            Enviar
                          </Button>
                        ) : (
                          <span className="registrador-sent">Enviado</span>
                        )}
                      </td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
              {enviarMutation.error && <p className="ui-form__alert" role="alert">No se pudo enviar la libreta: {enviarMutation.error.message}</p>}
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
            <SolicitanteFields form={nuevo} onChange={setNuevo} />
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

      <Modal open={libretaEditando !== null} title="Editar contenido de libreta" onClose={cerrarEdicion} footer={null}>
        <form className="ui-form" onSubmit={guardarEdicion}>
          <p className="registrador-modal__intro">Corrige los datos del solicitante o el tipo de libreta. Al terminar, podrás volver a enviarla.</p>
          <SolicitanteFields form={edicion} onChange={setEdicion} />
          <div className="ui-form__row">
            <Field label="Tipo de libreta">
              {(a11y) => <select {...a11y} required value={edicion.tipo_libreta_id} onChange={(e) => setEdicion({ ...edicion, tipo_libreta_id: e.target.value })}>
                <option value="">Selecciona…</option>{(tiposQuery.data ?? []).map((tipo) => <option key={tipo.id} value={tipo.id}>{tipo.nombre}</option>)}
              </select>}
            </Field>
          </div>
          {errorEdicion && <p className="ui-form__alert" role="alert">{errorEdicion}</p>}
          <div className="registrador-modal__actions">
            <Button variant="secondary" onClick={cerrarEdicion}>Cancelar</Button>
            <Button type="submit" loading={editarContenidoMutation.isPending}>Guardar cambios</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSession } from "@/entities/session";
import { UserAccountMenu } from "@/features/auth/user-menu";
import { LibretaSearchBar, getLibreta, getLibretas, libretaKeys, setLibretaEstado } from "@/entities/libreta";
import { formatDate } from "@/shared/lib";
import { Button, EmptyState, Modal, Pagination, QueryState } from "@/shared/ui";
import logo from "@/shared/assets/logo.png";
import "./RecepcionistaPage.css";

const ESTADOS_PENDIENTES = new Set(["recibido"]);
const ETIQUETAS_ESTADO = {
  recibido: "Recibido",
  revisado: "Revisado",
  devuelto_para_correccion: "Devuelto para corrección",
};

export function RecepcionistaPage() {
  const client = useQueryClient();
  const { user } = useSession();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [search, setSearch] = useState("");
  const [libretaSeleccionada, setLibretaSeleccionada] = useState(null);

  const libretasQuery = useQuery({
    queryKey: libretaKeys.list("recepcionista", page, pageSize, search),
    queryFn: ({ signal }) => getLibretas({ page, pageSize, search, signal }),
    placeholderData: (previous) => previous,
  });
  const detalleQuery = useQuery({
    queryKey: libretaKeys.detail(libretaSeleccionada),
    queryFn: ({ signal }) => getLibreta(libretaSeleccionada, { signal }),
    enabled: libretaSeleccionada !== null,
  });
  const cambiarEstado = useMutation({
    mutationFn: ({ id, estado }) => setLibretaEstado(id, estado),
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: libretaKeys.all });
      setLibretaSeleccionada(null);
    },
  });

  const libretas = libretasQuery.data?.results ?? [];
  const detalle = detalleQuery.data;

  return (
    <div className="recepcionista-page">
      <header className="recepcionista-topbar">
        <img src={logo} alt="Escudo de la Octava División" />
        <div className="recepcionista-topbar__identity"><strong>Libretas</strong><span>Servicio Militar · Recepcionista</span></div>
        <UserAccountMenu user={user} />
      </header>

      <main className="recepcionista-content">
        <header className="recepcionista-heading">
          <div><p className="recepcionista-eyebrow">Revisión de trámites</p><h1>Libretas recibidas</h1><p>Revisa los datos y marca cada libreta como revisada o devuelta para corrección.</p></div>
        </header>

        <LibretaSearchBar
          value={search}
          onChange={(next) => { setSearch(next); setPage(1); }}
          onClear={() => { setSearch(""); setPage(1); }}
          isFetching={libretasQuery.isFetching && !libretasQuery.isPending}
        />

        <QueryState query={libretasQuery} loadingLabel="Cargando libretas…">
          {libretas.length === 0 ? (
            <EmptyState
              title={search ? "No hay libretas que coincidan con la búsqueda" : "No hay libretas para mostrar"}
              action={search ? <Button variant="secondary" onClick={() => { setSearch(""); setPage(1); }}>Limpiar búsqueda</Button> : undefined}
            />
          ) : (
            <>
              <div className="recepcionista-table-wrap">
                <table className="recepcionista-table">
                  <thead><tr><th>Nro</th><th>Apellido y Nombres</th><th>Tipo de libreta</th><th>Grupo</th><th>Estado</th><th>Fecha de estado</th><th>Acción</th></tr></thead>
                  <tbody>{libretas.map((libreta, index) => {
                    const pendiente = ESTADOS_PENDIENTES.has(libreta.estado);
                    return (
                      <tr key={libreta.id}>
                        <td>{(page - 1) * pageSize + index + 1}</td>
                        <td>{[libreta.apellido_paterno, libreta.apellido_materno, libreta.primer_nombre, libreta.segundo_nombre].filter(Boolean).join(" ")}</td>
                        <td>{libreta.tipo_libreta}</td>
                        <td>{libreta.grupo}</td>
                        <td><span className={`recepcionista-state recepcionista-state--${libreta.estado}`}>{ETIQUETAS_ESTADO[libreta.estado] ?? libreta.estado}</span></td>
                        <td>{formatDate(libreta.fecha_de_estado)}</td>
                        <td>
                          {libreta.estado === "enviado" ? (
                            <Button
                              loading={cambiarEstado.isPending && cambiarEstado.variables?.id === libreta.id && cambiarEstado.variables?.estado === "recibido"}
                              disabled={cambiarEstado.isPending}
                              onClick={() => cambiarEstado.mutate({ id: libreta.id, estado: "recibido" })}
                            >
                              Recibir
                            </Button>
                          ) : pendiente ? (
                            <Button variant="secondary" onClick={() => { cambiarEstado.reset(); setLibretaSeleccionada(libreta.id); }}>Ver</Button>
                          ) : (
                            <span className="recepcionista-seen">Visto</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}</tbody>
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

      <Modal open={libretaSeleccionada !== null} title="Información de libreta" onClose={() => setLibretaSeleccionada(null)} footer={null}>
        {detalleQuery.isPending ? <p className="recepcionista-detail__muted">Cargando información…</p> : detalleQuery.error ? (
          <p className="ui-form__alert" role="alert">No se pudo cargar la libreta: {detalleQuery.error.message}</p>
        ) : detalle && (
          <div className="recepcionista-detail">
            <div className="recepcionista-detail__name">
              <span>Nombre completo</span>
              <h3>{[detalle.primer_nombre, detalle.segundo_nombre, detalle.apellido_paterno, detalle.apellido_materno].filter(Boolean).join(" ")}</h3>
            </div>
            <dl className="recepcionista-detail__facts">
              <div><dt>Edad:</dt><dd>{detalle.edad} años</dd></div>
              <div><dt>Estatura:</dt><dd>{detalle.estatura} m</dd></div>
              <div><dt>Peso:</dt><dd>{Number(detalle.peso).toFixed(1)} kg</dd></div>
              <div><dt>Grupo:</dt><dd>{detalle.grupo}</dd></div>
              <div><dt>Grupo sanguíneo:</dt><dd>{detalle.grupo_sanguineo}</dd></div>
            </dl>
            {cambiarEstado.error && <p className="ui-form__alert" role="alert">No se pudo actualizar el estado: {cambiarEstado.error.message}</p>}
            <p className="recepcionista-detail__prompt">Marcar como</p>
            <div className="recepcionista-detail__actions">
              <Button loading={cambiarEstado.isPending && cambiarEstado.variables?.estado === "revisado"} disabled={cambiarEstado.isPending} onClick={() => cambiarEstado.mutate({ id: detalle.id, estado: "revisado" })}>Revisado</Button>
              <Button variant="secondary" loading={cambiarEstado.isPending && cambiarEstado.variables?.estado === "devuelto_para_correccion"} disabled={cambiarEstado.isPending} onClick={() => cambiarEstado.mutate({ id: detalle.id, estado: "devuelto_para_correccion" })}>Devuelto para corrección</Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

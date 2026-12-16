import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSession } from "@/entities/session";
import { UserAccountMenu } from "@/features/auth/user-menu";
import { LibretaSearchBar, getLibretas, libretaKeys, setLibretaEstado } from "@/entities/libreta";
import { formatDate } from "@/shared/lib";
import { Button, EmptyState, Pagination, QueryState } from "@/shared/ui";
import logo from "@/shared/assets/logo.png";
import "./EntregadorPage.css";

const ESTADOS = {
  revisado: "Revisado",
  entregado: "Entregado",
  por_revertir: "Por revertir",
  revertido: "Revertido",
};

function plazoDeTreintaDias(diasRestantes) {
  if (diasRestantes === null || diasRestantes === undefined) return "—";
  if (diasRestantes < 0) return `Vencido por ${Math.abs(diasRestantes)} ${Math.abs(diasRestantes) === 1 ? "día" : "días"}`;
  if (diasRestantes === 0) return "Vence hoy";
  return `A ${diasRestantes} días del plazo`;
}

export function EntregadorPage() {
  const client = useQueryClient();
  const { user } = useSession();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [search, setSearch] = useState("");

  const libretasQuery = useQuery({
    queryKey: libretaKeys.list("entregador", page, pageSize, search),
    queryFn: ({ signal }) => getLibretas({ page, pageSize, search, signal }),
    placeholderData: (previous) => previous,
  });
  const cambiarEstado = useMutation({
    mutationFn: ({ id, estado }) => setLibretaEstado(id, estado),
    onSuccess: () => client.invalidateQueries({ queryKey: libretaKeys.all }),
  });

  const rows = libretasQuery.data?.results ?? [];

  return (
    <div className="entregador-page">
      <header className="entregador-topbar">
        <img src={logo} alt="Escudo de la Octava División" />
        <div className="entregador-topbar__identity"><strong>Libretas</strong><span>Servicio Militar · Entregador</span></div>
        <UserAccountMenu user={user} />
      </header>
      <main className="entregador-content">
        <header className="entregador-heading">
          <div><p className="entregador-eyebrow">Entrega y reversión</p><h1>Seguimiento de libretas</h1><p>Consulta el plazo de 30 días y actualiza el estado de cada libreta.</p></div>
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
              title={search ? "No hay libretas que coincidan con la búsqueda" : "No hay libretas para mostrar"}
              action={search ? <Button variant="secondary" onClick={() => { setSearch(""); setPage(1); }}>Limpiar búsqueda</Button> : undefined}
            />
          ) : (
            <>
              <div className="entregador-table-wrap">
                <table className="entregador-table">
                  <thead><tr><th>Nro</th><th>Apellido y Nombres</th><th>Tipo de libreta</th><th>Grupo</th><th>Estado</th><th>Fecha de estado</th><th>Plazo de 30 días</th><th>Acciones</th></tr></thead>
                  <tbody>{rows.map((item, index) => {
                    const libreta = item.output;
                    const entregado = libreta.estado === "entregado";
                    const porRevertir = libreta.estado === "por_revertir";
                    const revertido = libreta.estado === "revertido";
                    const siguienteEstadoReversion = porRevertir ? "revertido" : "por_revertir";
                    const etiquetaReversion = revertido
                      ? "Revertido"
                      : porRevertir
                        ? "Revertir definitivamente"
                        : "Revertir";
                    return (
                      <tr key={libreta.id}>
                        <td>{(page - 1) * pageSize + index + 1}</td>
                        <td>{[libreta.apellido_paterno, libreta.apellido_materno, libreta.primer_nombre, libreta.segundo_nombre].filter(Boolean).join(" ")}</td>
                        <td>{libreta.tipo_libreta}</td>
                        <td>{libreta.grupo}</td>
                        <td><span className={`entregador-state entregador-state--${libreta.estado}`}>{ESTADOS[libreta.estado] ?? libreta.estado}</span></td>
                        <td>{formatDate(libreta.fecha_de_estado)}</td>
                        <td><span className={`entregador-deadline ${item.isPast30DaysDue ? "entregador-deadline--late" : ""}`}>{plazoDeTreintaDias(item.days_remaining_30_days)}</span></td>
                        <td><div className="entregador-actions">
                          <Button variant="secondary" disabled={cambiarEstado.isPending || entregado || revertido} loading={cambiarEstado.isPending && cambiarEstado.variables?.id === libreta.id && cambiarEstado.variables?.estado === "entregado"} onClick={() => cambiarEstado.mutate({ id: libreta.id, estado: "entregado" })}>{entregado ? "Entregado" : "Entregar"}</Button>
                          <Button variant={porRevertir ? "danger" : "secondary"} disabled={cambiarEstado.isPending || entregado || revertido} loading={cambiarEstado.isPending && cambiarEstado.variables?.id === libreta.id && cambiarEstado.variables?.estado === siguienteEstadoReversion} onClick={() => cambiarEstado.mutate({ id: libreta.id, estado: siguienteEstadoReversion })}>{etiquetaReversion}</Button>
                        </div></td>
                      </tr>
                    );
                  })}</tbody>
                </table>
              </div>
              {cambiarEstado.error && <p className="entregador-error" role="alert">No se pudo cambiar el estado: {cambiarEstado.error.message}</p>}
              <Pagination
                page={page} pageSize={pageSize} count={libretasQuery.data?.count ?? 0}
                onPageChange={setPage} onPageSizeChange={(size) => { setPageSize(size); setPage(1); }}
                disabled={libretasQuery.isFetching}
              />
            </>
          )}
        </QueryState>
      </main>
    </div>
  );
}

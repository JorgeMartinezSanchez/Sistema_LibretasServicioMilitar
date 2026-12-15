import { useQuery } from "@tanstack/react-query";
import { useSession } from "@/entities/session";
import { getParte, libretaKeys } from "@/entities/libreta";
import { UserAccountMenu } from "@/features/auth/user-menu";
import { EmptyState, QueryState } from "@/shared/ui";
import logo from "@/shared/assets/logo.png";
import "./SupervisorPage.css";

const ESTADOS = [
  ["registrado", "Registrado"],
  ["enviado", "Enviado"],
  ["recibido", "Recibido"],
  ["devuelto_para_correccion", "Devuelto para corrección"],
  ["revisado", "Revisado"],
  ["entregado", "Entregado"],
  ["por_revertir", "Por revertir"],
  ["revertido", "Revertido"],
];

const numero = new Intl.NumberFormat("es-BO");

export function SupervisorPage() {
  const { user } = useSession();
  const parteQuery = useQuery({
    queryKey: libretaKeys.parte,
    queryFn: ({ signal }) => getParte({ signal }),
  });
  const parte = parteQuery.data ?? {};
  const tipos = Object.keys(parte).filter((nombre) => nombre !== "total");
  const filas = [...tipos, ...(parte.total ? ["total"] : [])];

  return (
    <div className="supervisor-page">
      <header className="supervisor-topbar">
        <img src={logo} alt="Escudo de la Octava División" />
        <div className="supervisor-topbar__identity"><strong>Libretas</strong><span>Servicio Militar · Supervisor</span></div>
        <UserAccountMenu user={user} />
      </header>
      <main className="supervisor-content">
        <header className="supervisor-heading">
          <div><p className="supervisor-eyebrow">Resumen general</p><h1>Parte de libretas</h1><p>Cantidad de libretas por tipo y estado.</p></div>
        </header>
        <QueryState query={parteQuery} loadingLabel="Cargando parte…">
          {filas.length === 0 ? <EmptyState title="No hay datos para mostrar" /> : (
            <div className="supervisor-table-wrap">
              <table className="supervisor-table">
                <thead>
                  <tr><th>Tipo de libreta</th>{ESTADOS.map(([, etiqueta]) => <th key={etiqueta}>{etiqueta}</th>)}<th>Total</th></tr>
                </thead>
                <tbody>
                  {filas.map((nombre) => {
                    const total = nombre === "total";
                    const valores = parte[nombre] ?? {};
                    return (
                      <tr key={nombre} className={total ? "supervisor-table__total" : undefined}>
                        <th scope="row">{total ? "TOTAL GENERAL" : nombre}</th>
                        {ESTADOS.map(([estado]) => <td key={estado}>{numero.format(valores[estado] ?? 0)}</td>)}
                        <td>{numero.format(valores.total ?? 0)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </QueryState>
      </main>
    </div>
  );
}

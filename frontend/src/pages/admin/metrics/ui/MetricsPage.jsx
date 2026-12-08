import { MetricsOverview } from "@/widgets/metrics-overview";
import { PageHeader } from "@/shared/ui";

export function MetricsPage() {
  return (
    <>
      <PageHeader title="Métricas" description="Estado general de las libretas y la actividad del sistema." />
      <MetricsOverview />
    </>
  );
}

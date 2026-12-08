import { AuditLog } from "@/widgets/audit-log";
import { PageHeader } from "@/shared/ui";

export function AuditPage() {
  return (
    <>
      <PageHeader title="Auditoría" description="Quién hizo qué y cuándo: inicios de sesión, cambios de estado, cambios de rol y más." />
      <AuditLog />
    </>
  );
}

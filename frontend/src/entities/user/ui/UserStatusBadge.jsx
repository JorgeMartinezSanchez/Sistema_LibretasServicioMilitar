import { Badge } from "@/shared/ui";

export function UserStatusBadge({ active }) {
  return <Badge tone={active ? "green" : "neutral"}>{active ? "Activo" : "Inactivo"}</Badge>;
}

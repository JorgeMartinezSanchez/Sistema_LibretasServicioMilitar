import { Badge } from "@/shared/ui";
import { ROLE_LABELS, ROLE_TONES } from "../model/roles";

export function RoleBadge({ role }) {
  return <Badge tone={ROLE_TONES[role] ?? "neutral"}>{ROLE_LABELS[role] ?? role}</Badge>;
}

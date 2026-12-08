import { Badge } from "@/shared/ui";
import { AUDIT_ACTION_LABELS, AUDIT_ACTION_TONES } from "../model/actions";

export function AuditActionBadge({ action }) {
  return <Badge tone={AUDIT_ACTION_TONES[action] ?? "neutral"}>{AUDIT_ACTION_LABELS[action] ?? action}</Badge>;
}

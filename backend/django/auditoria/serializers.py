from rest_framework import serializers

from .models import EventoAuditoria


class EventoAuditoriaSerializer(serializers.ModelSerializer):
    """Forma del evento que espera el panel (docs/admin-panel.md) + 'cambios' (antes/después)."""

    actor_id = serializers.IntegerField(source="usuario_id", read_only=True)

    class Meta:
        model = EventoAuditoria
        fields = ["id", "timestamp", "actor", "actor_id", "action", "entity", "entity_id", "detail", "ip", "cambios"]
        read_only_fields = fields

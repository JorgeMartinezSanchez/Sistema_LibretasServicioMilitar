import django_filters

from .models import Accion, Entidad, EventoAuditoria
from .reglas import validar_rango_fechas


class EventoAuditoriaFilter(django_filters.FilterSet):
    action = django_filters.ChoiceFilter(choices=Accion.choices)
    entity = django_filters.ChoiceFilter(choices=Entidad.choices)
    date_from = django_filters.DateFilter(field_name="timestamp", lookup_expr="date__gte")
    date_to = django_filters.DateFilter(field_name="timestamp", lookup_expr="date__lte")
    actor_id = django_filters.NumberFilter(field_name="usuario_id")

    class Meta:
        model = EventoAuditoria
        fields = ["action", "entity", "entity_id", "actor_id", "date_from", "date_to"]

    def filter_queryset(self, queryset):
        datos = self.form.cleaned_data
        validar_rango_fechas(datos.get("date_from"), datos.get("date_to"))
        return super().filter_queryset(queryset)

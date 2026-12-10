from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import EventoAuditoriaFilter
from .metricas import resumen
from .models import EventoAuditoria
from .permissions import PuedeVerAuditoria
from .reglas import validar_dias_metricas
from .serializers import EventoAuditoriaSerializer


class EventoAuditoriaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /api/audit/  (ADMIN y SUPERVISOR, solo lectura)
      GET ?page&page_size&search&action&entity&entity_id&actor_id&date_from&date_to&ordering
    """

    permission_classes = [PuedeVerAuditoria]
    serializer_class = EventoAuditoriaSerializer
    queryset = EventoAuditoria.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = EventoAuditoriaFilter
    search_fields = ["actor", "detail", "entity", "entity_id", "ip"]
    ordering_fields = ["timestamp", "actor", "action", "entity"]
    ordering = ["-timestamp", "-id"]


class MetricasResumenView(APIView):
    """GET /api/metrics/summary/?days=7|30|90  (ADMIN y SUPERVISOR)"""

    permission_classes = [PuedeVerAuditoria]

    def get(self, request):
        dias = validar_dias_metricas(request.query_params.get("days"))
        return Response(resumen(dias))

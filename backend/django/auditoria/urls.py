from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import EventoAuditoriaViewSet, MetricasResumenView

router = DefaultRouter()
router.register("audit", EventoAuditoriaViewSet, basename="auditoria")

urlpatterns = [
    path("metrics/summary/", MetricasResumenView.as_view(), name="metrics-summary"),
    path("", include(router.urls)),
]

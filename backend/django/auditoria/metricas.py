"""Cálculo de /api/metrics/summary/ (solo lectura, conteos agregados)."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

from libretas.models import EstadoLibreta, Libreta
from usuarios.models import Rol

from .models import Accion, EventoAuditoria


def contar_libretas_por_estado():
    """{codigo_estado: total}. Separado para poder simularlo en tests con SQLite (la tabla vive en el esquema 'content')."""
    return dict(Libreta.objects.values_list("estado").annotate(total=Count("id")).order_by())


def resumen(dias):
    Usuario = get_user_model()
    ahora = timezone.now()
    hoy = timezone.localdate(ahora)
    inicio = hoy - timedelta(days=dias - 1)

    por_estado = contar_libretas_por_estado()
    por_rol = dict(Usuario.objects.values_list("role").annotate(total=Count("id")).order_by())
    por_dia = dict(
        EventoAuditoria.objects.filter(timestamp__date__gte=inicio)
        # El login del administrador es actividad operativa del panel, no se
        # contabiliza en la gráfica de actividad de usuarios.
        .exclude(action=Accion.LOGIN, usuario__role=Rol.ADMIN)
        .annotate(fecha=TruncDate("timestamp"))
        .values_list("fecha")
        .annotate(total=Count("id"))
        .order_by()
    )
    actividad = [
        {"fecha": (inicio + timedelta(days=i)).isoformat(), "total": por_dia.get(inicio + timedelta(days=i), 0)}
        for i in range(dias)
    ]

    return {
        "generated_at": ahora.isoformat(),
        "days": dias,
        "total_usuarios": sum(por_rol.values()),
        "usuarios_activos": Usuario.objects.filter(is_active=True).count(),
        "total_libretas": sum(por_estado.values()),
        "eventos_periodo": sum(d["total"] for d in actividad),
        "libretas_por_estado": [
            {"estado": valor, "label": etiqueta.capitalize(), "total": por_estado.get(valor, 0)}
            for valor, etiqueta in EstadoLibreta.choices
        ],
        "usuarios_por_rol": [{"role": valor, "total": por_rol.get(valor, 0)} for valor in Rol.values],
        "actividad_diaria": actividad,
    }

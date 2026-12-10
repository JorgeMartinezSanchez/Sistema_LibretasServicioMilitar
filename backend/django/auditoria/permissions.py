from rest_framework.permissions import BasePermission

from .reglas import puede_ver_auditoria


class PuedeVerAuditoria(BasePermission):
    message = "Tu rol no tiene acceso a la auditoría ni a las métricas."

    def has_permission(self, request, view):
        return puede_ver_auditoria(request.user)

from rest_framework.permissions import BasePermission

from .reglas import puede_gestionar_usuarios, puede_ver_panel


class EsAdmin(BasePermission):
    message = "Solo un administrador puede realizar esta acción."

    def has_permission(self, request, view):
        return puede_gestionar_usuarios(request.user)


class PuedeVerPanel(BasePermission):
    message = "Tu rol no tiene acceso al panel de administración."

    def has_permission(self, request, view):
        return puede_ver_panel(request.user)

"""
Rutas de la API. No se usa el admin de Django: el panel de administración es
propio (frontend, admin.dominio.com).
"""
from django.urls import include, path

urlpatterns = [
    path("api/", include("usuarios.urls")),
    path("api/", include("auditoria.urls")),
]

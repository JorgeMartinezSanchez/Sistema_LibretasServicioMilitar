from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CsrfView, LoginView, LogoutView, MeView, UsuarioViewSet

router = DefaultRouter()
router.register("users", UsuarioViewSet, basename="usuario")

urlpatterns = [
    path("auth/csrf/", CsrfView.as_view(), name="auth-csrf"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("", include(router.urls)),
]

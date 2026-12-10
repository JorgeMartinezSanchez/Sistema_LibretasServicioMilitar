"""
Autenticación con JWT guardado en una cookie httpOnly.

El mismo token (firmado con JWT_SIGNING_KEY) lo puede validar Flask, así la
sesión es compartida entre backend.dominio.com y servicios.dominio.com.
Como el navegador envía la cookie solo, se exige CSRF en métodos que
modifican datos (igual que hace SessionAuthentication de DRF).
"""
from django.conf import settings
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import AccessToken


class _CSRFCheck(CsrfViewMiddleware):
    def _reject(self, request, reason):
        return reason


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        header = self.get_header(request)
        if header is not None:
            # Cabecera Authorization: Bearer ... (clientes que no son navegador)
            return super().authenticate(request)

        raw_token = request.COOKIES.get(settings.JWT_COOKIE["NAME"])
        if not raw_token:
            return None

        validated = self.get_validated_token(raw_token)
        user = self.get_user(validated)
        self._enforce_csrf(request)
        return user, validated

    def _enforce_csrf(self, request):
        check = _CSRFCheck(lambda req: None)
        check.process_request(request)
        reason = check.process_view(request, None, (), {})
        if reason:
            raise exceptions.PermissionDenied(f"CSRF Failed: {reason}")


def usuario_de_la_cookie(request):
    """
    Usuario del JWT de la cookie, o None si no hay cookie o ya no es válida.
    Solo para saber quién cierra sesión (auditoría); no exige CSRF ni lanza errores.
    """
    raw_token = request.COOKIES.get(settings.JWT_COOKIE["NAME"])
    if not raw_token:
        return None
    auth = JWTAuthentication()
    try:
        return auth.get_user(auth.get_validated_token(raw_token))
    except Exception:
        return None


def set_jwt_cookie(response, user):
    token = AccessToken.for_user(user)
    token["role"] = user.role
    token["email"] = user.email
    cfg = settings.JWT_COOKIE
    response.set_cookie(
        cfg["NAME"],
        str(token),
        max_age=int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=cfg["SECURE"],
        samesite=cfg["SAMESITE"],
        domain=cfg["DOMAIN"],
        path="/",
    )
    return response


def delete_jwt_cookie(response):
    cfg = settings.JWT_COOKIE
    response.delete_cookie(cfg["NAME"], path="/", domain=cfg["DOMAIN"], samesite=cfg["SAMESITE"])
    return response

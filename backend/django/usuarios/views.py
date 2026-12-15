from django.contrib.auth import user_logged_in
from django.db import transaction
from django.db.models import Q, Value
from django.db.models.functions import Concat
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.servicio import registrar_creacion_usuario, registrar_edicion_usuario, registrar_logout
from personas.models import Militar, Rango

from .authentication import delete_jwt_cookie, set_jwt_cookie, usuario_de_la_cookie
from .filters import UsuarioFilter
from .models import Usuario
from .permissions import EsAdmin
from .serializers import (
    CrearMilitarSerializer,
    CrearUsuarioSerializer,
    EditarUsuarioSerializer,
    LoginSerializer,
    MilitarOpcionSerializer,
    RangoOpcionSerializer,
    SesionSerializer,
    UsuarioSerializer,
)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """GET /api/auth/csrf/ -> pone la cookie csrftoken (el frontend la lee y la reenvía)."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(status=status.HTTP_204_NO_CONTENT)


class LoginView(APIView):
    """POST /api/auth/login/ {email, password} -> {user} + cookie con el JWT."""

    # Sin autenticación: una cookie vencida no debe impedir volver a entrar.
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        # Actualiza last_login y registra el LOGIN en auditoría (auditoria/signals.py).
        user_logged_in.send(sender=user.__class__, request=request, user=user)
        response = Response({"user": SesionSerializer(user).data})
        return set_jwt_cookie(response, user)


class LogoutView(APIView):
    """POST /api/auth/logout/ -> borra la cookie."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        usuario = usuario_de_la_cookie(request)
        if usuario is not None:
            registrar_logout(usuario, request=request)
        return delete_jwt_cookie(Response(status=status.HTTP_204_NO_CONTENT))


class MeView(APIView):
    """GET /api/auth/me/ -> usuario autenticado (401 si no hay sesión)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(SesionSerializer(request.user).data)


class RangosView(APIView):
    permission_classes = [EsAdmin]

    def get(self, request):
        return Response(RangoOpcionSerializer(Rango.objects.order_by("nombre"), many=True).data)


class MilitaresDisponiblesView(APIView):
    permission_classes = [EsAdmin]

    def get(self, request):
        militares = Militar.objects.filter(usuario__isnull=True, persona__isnull=False).select_related("persona", "rango")
        busqueda = request.query_params.get("q", "").strip()
        if busqueda:
            for termino in busqueda.split():
                militares = militares.filter(
                    Q(persona__primer_nombre__icontains=termino)
                    | Q(persona__segundo_nombre__icontains=termino)
                    | Q(persona__apellido_paterno__icontains=termino)
                    | Q(persona__apellido_materno__icontains=termino)
                )
        militares = militares.order_by("id")[:100]
        return Response(MilitarOpcionSerializer(militares, many=True).data)

    @transaction.atomic
    def post(self, request):
        serializer = CrearMilitarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        militar = serializer.save()
        return Response(MilitarOpcionSerializer(militar).data, status=status.HTTP_201_CREATED)


class UsuarioViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin,
                     mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """
    /api/users/  (solo ADMIN)
      GET    ?page&page_size&search&role&is_active&ordering
      POST   {username, first_name, last_name, email, role, password?}
      PATCH  /:id/ {role?, is_active?, first_name?, last_name?}
    """

    permission_classes = [EsAdmin]
    http_method_names = ["get", "post", "patch", "head", "options"]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UsuarioFilter
    search_fields = ["username", "first_name", "last_name", "email"]
    ordering_fields = ["username", "full_name_sort", "email", "role", "date_joined", "last_login"]
    ordering = ["-date_joined"]

    def get_queryset(self):
        return Usuario.objects.annotate(full_name_sort=Concat("first_name", Value(" "), "last_name"))

    def get_serializer_class(self):
        if self.action == "create":
            return CrearUsuarioSerializer
        if self.action in ("update", "partial_update"):
            return EditarUsuarioSerializer
        return UsuarioSerializer

    def list(self, request, *args, **kwargs):
        # El frontend ordena por "full_name"; en la BD es el campo anotado.
        ordering = request.query_params.get("ordering", "")
        if ordering.lstrip("-") == "full_name":
            request.query_params._mutable = True
            request.query_params["ordering"] = ordering.replace("full_name", "full_name_sort")
            request.query_params._mutable = False
        return super().list(request, *args, **kwargs)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        registrar_creacion_usuario(request.user, user, request=request)
        return Response(UsuarioSerializer(user).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def perform_update(self, serializer):
        campos = [c for c in serializer.validated_data]
        antes = {c: getattr(serializer.instance, c) for c in campos}
        user = serializer.save()
        despues = {c: getattr(user, c) for c in campos}
        registrar_edicion_usuario(self.request.user, user, antes, despues, request=self.request)

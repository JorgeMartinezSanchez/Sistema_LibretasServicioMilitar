from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models

class Rol(models.TextChoices):
    ADMIN = "ADMIN", "Administrador"
    SUPERVISOR = "SUPERVISOR", "Supervisor"
    REGISTRADOR = "REGISTRADOR", "Registrador"
    RECEPCIONISTA = "RECEPCIONISTA", "Recepcionista"
    ENTREGADOR = "ENTREGADOR", "Entregador"


class UsuarioManager(UserManager):
    """Igual que el de Django, pero el correo se normaliza a minúsculas."""

    def _create_user_object(self, username, email, password, **extra_fields):
        email = self.normalize_email(email).lower()
        return super()._create_user_object(username, email, password, **extra_fields)

    def create_superuser(self, username=None, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", Rol.ADMIN)
        return super().create_superuser(username, email, password, **extra_fields)


class Usuario(AbstractUser):
    """
    Usuario del sistema. Se inicia sesión con el correo (USERNAME_FIELD),
    tanto en la app principal como en el panel de administración.
    """

    email = models.EmailField("correo electrónico", unique=True)
    role = models.CharField("rol", max_length=20, choices=Rol.choices, default=Rol.REGISTRADOR)

    militar = models.OneToOneField(
        "personas.Militar",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="usuario",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    objects = UsuarioManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        ordering = ["-date_joined"]

    @property
    def full_name(self):
        return self.get_full_name()

    def __str__(self):
        return self.email

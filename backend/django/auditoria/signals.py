from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .servicio import registrar_login


@receiver(user_logged_in, dispatch_uid="auditoria_login")
def auditar_login(sender, request, user, **kwargs):
    # LoginView (y en el futuro GitHub/Google) envía esta señal.
    metodo = getattr(request, "metodo_login", None) if request is not None else None
    registrar_login(user, request=request, metodo=metodo or "Correo/contraseña")

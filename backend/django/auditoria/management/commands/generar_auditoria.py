"""
Llena la bitácora con eventos de prueba (requisito: 100k filas por tabla).

    python manage.py generar_auditoria                 # 100 000 eventos
    python manage.py generar_auditoria --cantidad 5000 --dias 90 --semilla 2026 --borrar
"""
import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from auditoria.models import Accion, Entidad, EventoAuditoria
from libretas.models import Libreta
from usuarios.models import Rol

LOTE = 5000
PESOS = {
    Accion.LOGIN: 25, Accion.LOGOUT: 10, Accion.CREATE: 20, Accion.UPDATE: 20,
    Accion.DELETE: 3, Accion.STATE_CHANGE: 20, Accion.ROLE_CHANGE: 2,
}


class Command(BaseCommand):
    help = "Genera eventos de auditoría de prueba repartidos en los últimos N días."

    def add_arguments(self, parser):
        parser.add_argument("--cantidad", type=int, default=100_000)
        parser.add_argument("--dias", type=int, default=90)
        parser.add_argument("--semilla", type=int, default=2026)
        parser.add_argument("--borrar", action="store_true", help="Vacía la bitácora antes (solo desarrollo).")

    def handle(self, *args, cantidad, dias, semilla, borrar, **options):
        usuarios = list(get_user_model().objects.values_list("id", "username")[:500])
        if not usuarios:
            raise CommandError("No hay usuarios. Corre antes: python manage.py crear_usuarios_demo")
        if borrar:
            # QuerySet.delete() no pasa por EventoAuditoria.delete(): solo para datos de prueba.
            EventoAuditoria.objects.all()._raw_delete(EventoAuditoria.objects.db)

        rnd = random.Random(semilla)
        ahora = timezone.now()
        acciones, pesos = list(PESOS), list(PESOS.values())
        estados = Libreta.EstadoLibreta
        creados = 0
        while creados < cantidad:
            lote = []
            for _ in range(min(LOTE, cantidad - creados)):
                uid, username = rnd.choice(usuarios)
                accion = rnd.choices(acciones, pesos)[0]
                entidad, detalle, cambios = self._detalle(rnd, accion, estados)
                lote.append(EventoAuditoria(
                    timestamp=ahora - timedelta(seconds=rnd.randint(0, dias * 86400)),
                    usuario_id=uid, actor=username, action=accion, entity=entidad,
                    entity_id=None if entidad == Entidad.SESION else rnd.randint(1, 100_000),
                    detail=detalle, cambios=cambios,
                    ip=f"10.{rnd.randint(0, 255)}.{rnd.randint(0, 255)}.{rnd.randint(1, 254)}",
                ))
            EventoAuditoria.objects.bulk_create(lote)
            creados += len(lote)
            self.stdout.write(f"  {creados}/{cantidad}")
        self.stdout.write(self.style.SUCCESS(f"Listo: {creados} eventos de auditoría."))

    @staticmethod
    def _detalle(rnd, accion, estados):
        if accion in (Accion.LOGIN, Accion.LOGOUT):
            return Entidad.SESION, rnd.choice(["Correo/contraseña", "GitHub", "Google"]) if accion == Accion.LOGIN else "", {}
        if accion == Accion.ROLE_CHANGE:
            antes, despues = rnd.sample(Rol.values, 2)
            return Entidad.USUARIO, f"Rol cambiado a {despues}", {"role": {"antes": antes, "despues": despues}}
        if accion == Accion.STATE_CHANGE:
            antes, despues = rnd.sample(list(estados), 2)
            return (Entidad.LIBRETA, f"{antes.label.capitalize()} → {despues.label.capitalize()}",
                    {"estado": {"antes": antes.value, "despues": despues.value}})
        return rnd.choice([Entidad.LIBRETA, Entidad.USUARIO, Entidad.CIVIL, Entidad.MILITAR]), "", {}

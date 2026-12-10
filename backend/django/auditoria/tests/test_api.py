from datetime import timedelta
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from auditoria.models import Accion, Entidad, EventoAuditoria
from auditoria.servicio import registrar
from usuarios.models import Rol, Usuario

PASSWORD = "Clave-segura-123"


def crear(email, role=Rol.REGISTRADOR, **extra):
    return Usuario.objects.create_user(
        username=email.split("@")[0], email=email, password=PASSWORD, role=role,
        first_name="Nombre", last_name="Apellido", **extra,
    )


class Base(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = crear("admin@x.bo", Rol.ADMIN)
        self.supervisor = crear("super@x.bo", Rol.SUPERVISOR)
        self.registrador = crear("reg@x.bo")

    def login(self, email="admin@x.bo"):
        self.client.get("/api/auth/csrf/")
        self.csrf = self.client.cookies["csrftoken"].value
        response = self.client.post("/api/auth/login/", {"email": email, "password": PASSWORD}, format="json",
                                    HTTP_X_CSRFTOKEN=self.csrf, REMOTE_ADDR="10.1.2.3")
        self.assertEqual(response.status_code, 200)

    def post(self, url, data=None):
        return self.client.post(url, data or {}, format="json", HTTP_X_CSRFTOKEN=self.csrf)

    def patch(self, url, data):
        return self.client.patch(url, data, format="json", HTTP_X_CSRFTOKEN=self.csrf)


class EventosRegistradosTests(Base):
    def test_login_y_logout_quedan_registrados(self):
        self.login()
        login = EventoAuditoria.objects.get(action=Accion.LOGIN)
        self.assertEqual((login.usuario, login.entity, login.ip, login.detail), (self.admin, Entidad.SESION, "10.1.2.3", "Correo/contraseña"))
        self.post("/api/auth/logout/")
        self.assertEqual(EventoAuditoria.objects.get(action=Accion.LOGOUT).usuario, self.admin)

    def test_login_fallido_no_registra_evento(self):
        self.client.post("/api/auth/login/", {"email": "admin@x.bo", "password": "mala"}, format="json")
        self.assertFalse(EventoAuditoria.objects.exists())

    def test_logout_sin_sesion_no_registra(self):
        self.client.post("/api/auth/logout/")
        self.assertFalse(EventoAuditoria.objects.exists())

    def test_crear_usuario_registra_create(self):
        self.login()
        response = self.post("/api/users/", {"username": "nuevo", "first_name": "N", "last_name": "U",
                                             "email": "nuevo@x.bo", "role": "ENTREGADOR", "password": "Otra-clave-987"})
        self.assertEqual(response.status_code, 201)
        evento = EventoAuditoria.objects.get(action=Accion.CREATE)
        self.assertEqual((evento.entity, evento.entity_id, evento.usuario), (Entidad.USUARIO, response.json()["id"], self.admin))
        self.assertNotIn("password", evento.cambios)

    def test_cambio_de_rol_registra_role_change_con_antes_y_despues(self):
        self.login()
        self.patch(f"/api/users/{self.registrador.pk}/", {"role": "SUPERVISOR"})
        evento = EventoAuditoria.objects.get(action=Accion.ROLE_CHANGE)
        self.assertEqual(evento.entity_id, self.registrador.pk)
        self.assertEqual(evento.cambios, {"role": {"antes": "REGISTRADOR", "despues": "SUPERVISOR"}})

    def test_desactivar_registra_update_y_sin_cambios_no_registra(self):
        self.login()
        self.patch(f"/api/users/{self.registrador.pk}/", {"is_active": False})
        self.assertEqual(EventoAuditoria.objects.get(action=Accion.UPDATE).detail, "Cuenta desactivada")
        self.patch(f"/api/users/{self.registrador.pk}/", {"is_active": False})
        self.assertEqual(EventoAuditoria.objects.filter(action=Accion.UPDATE).count(), 1)

    def test_edicion_rechazada_por_regla_no_registra(self):
        self.login()
        self.assertEqual(self.patch(f"/api/users/{self.admin.pk}/", {"role": "SUPERVISOR"}).status_code, 400)
        self.assertFalse(EventoAuditoria.objects.filter(action=Accion.ROLE_CHANGE).exists())


class AuditApiTests(Base):
    def setUp(self):
        super().setUp()
        ahora = timezone.now()
        registrar(self.admin, Accion.STATE_CHANGE, Entidad.LIBRETA, 42, "Registrado → Enviado")
        registrar(self.supervisor, Accion.ROLE_CHANGE, Entidad.USUARIO, 7, "Rol cambiado a ADMIN")
        viejo = registrar(self.admin, Accion.DELETE, Entidad.MILITAR, 9)
        EventoAuditoria.objects.filter(pk=viejo.pk).update(timestamp=ahora - timedelta(days=40))

    def test_permisos(self):
        self.assertEqual(self.client.get("/api/audit/").status_code, 401)
        self.login("reg@x.bo")
        self.assertEqual(self.client.get("/api/audit/").status_code, 403)
        self.login("super@x.bo")
        self.assertEqual(self.client.get("/api/audit/").status_code, 200)

    def test_forma_paginada_y_campos_del_contrato(self):
        self.login()
        data = self.client.get("/api/audit/?page_size=2").json()
        self.assertEqual(set(data), {"count", "next", "previous", "results"})
        self.assertEqual(data["count"], 4)  # 3 + el LOGIN del admin
        self.assertEqual(len(data["results"]), 2)
        self.assertTrue({"id", "timestamp", "actor", "actor_id", "action", "entity", "entity_id", "detail", "ip"} <= set(data["results"][0]))
        self.assertEqual(data["results"][0]["action"], "LOGIN")  # más reciente primero

    def test_filtros_busqueda_y_orden(self):
        self.login()
        get = lambda q: self.client.get(f"/api/audit/?{q}").json()  # noqa: E731
        self.assertEqual(get("action=STATE_CHANGE")["results"][0]["entity_id"], 42)
        self.assertEqual(get("entity=Usuario")["count"], 1)
        self.assertEqual(get("search=enviado")["count"], 1)
        self.assertEqual(get("search=super")["count"], 1)
        hoy = timezone.localdate()
        self.assertEqual(get(f"date_from={hoy - timedelta(days=41)}&date_to={hoy - timedelta(days=39)}")["count"], 1)
        self.assertEqual(get("ordering=timestamp")["results"][0]["action"], "DELETE")

    def test_rango_de_fechas_invalido_da_400(self):
        self.login()
        response = self.client.get("/api/audit/?date_from=2026-02-01&date_to=2026-01-01")
        self.assertEqual(response.status_code, 400)
        self.assertIn("date_from", response.json())

    def test_es_solo_lectura(self):
        self.login()
        self.assertEqual(self.post("/api/audit/", {"action": "LOGIN"}).status_code, 405)
        evento = EventoAuditoria.objects.first()
        self.assertEqual(self.client.delete(f"/api/audit/{evento.pk}/", HTTP_X_CSRFTOKEN=self.csrf).status_code, 405)


class MetricasApiTests(Base):
    def test_permisos(self):
        self.assertEqual(self.client.get("/api/metrics/summary/").status_code, 401)
        self.login("reg@x.bo")
        self.assertEqual(self.client.get("/api/metrics/summary/").status_code, 403)

    @mock.patch("auditoria.metricas.contar_libretas_por_estado", return_value={"REG": 5, "ENV": 2})
    def test_resumen(self, _libretas):
        self.login("super@x.bo")
        data = self.client.get("/api/metrics/summary/?days=7").json()
        self.assertEqual(data["days"], 7)
        self.assertEqual((data["total_usuarios"], data["usuarios_activos"]), (3, 3))
        self.assertEqual(len(data["actividad_diaria"]), 7)
        self.assertEqual(data["eventos_periodo"], 1)  # el login
        self.assertEqual(data["actividad_diaria"][-1], {"fecha": timezone.localdate().isoformat(), "total": 1})
        roles = {r["role"]: r["total"] for r in data["usuarios_por_rol"]}
        self.assertEqual(roles, {"ADMIN": 1, "SUPERVISOR": 1, "REGISTRADOR": 1, "RECEPCIONISTA": 0, "ENTREGADOR": 0})
        self.assertEqual(data["libretas_por_estado"][0], {"estado": "REG", "label": "Registrado", "total": 5})
        self.assertEqual(data["libretas_por_estado"][3], {"estado": "DEV", "label": "Devuelto para corrección", "total": 0})
        self.assertEqual(data["total_libretas"], 7)
        self.assertEqual(len(data["libretas_por_estado"]), 8)

    @mock.patch("auditoria.metricas.contar_libretas_por_estado", return_value={})
    def test_resumen_por_defecto_30_dias(self, _libretas):
        self.login()
        self.assertEqual(len(self.client.get("/api/metrics/summary/").json()["actividad_diaria"]), 30)

    def test_dias_invalidos_da_400(self):
        self.login()
        self.assertEqual(self.client.get("/api/metrics/summary/?days=15").status_code, 400)


class GenerarAuditoriaTests(TestCase):
    def test_comando_genera_eventos(self):
        crear("admin@x.bo", Rol.ADMIN)
        call_command("generar_auditoria", cantidad=120, stdout=StringIO())
        self.assertEqual(EventoAuditoria.objects.count(), 120)

from datetime import date

from django.test import RequestFactory, SimpleTestCase, TestCase
from rest_framework.exceptions import ValidationError

from auditoria.models import Accion, Entidad, EventoAuditoria
from auditoria.reglas import (
    EventoInmutableError, accion_para_cambio_de_usuario, describir_cambio_de_usuario, diferencias, ip_del_request,
    limpiar_cambios, puede_ver_auditoria, validar_dias_metricas, validar_rango_fechas,
)
from auditoria.servicio import registrar
from usuarios.models import Rol, Usuario


def crear(email, role=Rol.REGISTRADOR, **extra):
    return Usuario.objects.create_user(username=email.split("@")[0], email=email, password="Clave-segura-123", role=role, **extra)


class ReglasConBaseTests(TestCase):
    def test_rn_a1_evento_no_se_modifica_ni_borra(self):
        evento = registrar(None, Accion.LOGIN, Entidad.SESION)
        evento.detail = "cambiado"
        with self.assertRaises(EventoInmutableError):
            evento.save()
        with self.assertRaises(EventoInmutableError):
            evento.delete()
        self.assertEqual(EventoAuditoria.objects.get().detail, "")

    def test_rn_a2_solo_admin_y_supervisor_activos(self):
        self.assertTrue(puede_ver_auditoria(crear("a@x.bo", Rol.ADMIN)))
        self.assertTrue(puede_ver_auditoria(crear("s@x.bo", Rol.SUPERVISOR)))
        self.assertFalse(puede_ver_auditoria(crear("r@x.bo")))
        self.assertFalse(puede_ver_auditoria(crear("i@x.bo", Rol.ADMIN, is_active=False)))
        self.assertFalse(puede_ver_auditoria(None))

    def test_registrar_guarda_copia_del_actor(self):
        admin = crear("a@x.bo", Rol.ADMIN)
        evento = registrar(admin, Accion.CREATE, Entidad.USUARIO, 5, cambios={"password": "x", "role": {"antes": None, "despues": "ADMIN"}})
        self.assertEqual((evento.actor, evento.usuario_id), ("a", admin.pk))
        self.assertNotIn("password", evento.cambios)


class ReglasPurasTests(SimpleTestCase):
    def test_rn_a3_no_guarda_datos_sensibles(self):
        self.assertEqual(limpiar_cambios({"password": 1, "Token": 2, "role": 3}), {"role": 3})
        self.assertEqual(diferencias({"password": "a"}, {"password": "b"}), {})

    def test_diferencias_solo_campos_que_cambian(self):
        self.assertEqual(
            diferencias({"role": "ADMIN", "first_name": "Ana"}, {"role": "SUPERVISOR", "first_name": "Ana"}),
            {"role": {"antes": "ADMIN", "despues": "SUPERVISOR"}},
        )

    def test_rn_a4_cambio_de_rol_es_role_change(self):
        self.assertEqual(accion_para_cambio_de_usuario({"role": {}}), Accion.ROLE_CHANGE)
        self.assertEqual(accion_para_cambio_de_usuario({"is_active": {}}), Accion.UPDATE)
        self.assertIsNone(accion_para_cambio_de_usuario({}))

    def test_describir_cambio(self):
        texto = describir_cambio_de_usuario({
            "role": {"antes": "ADMIN", "despues": "SUPERVISOR"},
            "is_active": {"antes": True, "despues": False},
            "first_name": {"antes": "a", "despues": "b"},
        })
        self.assertEqual(texto, "Rol cambiado a SUPERVISOR; Cuenta desactivada; Campos: first_name")

    def test_rn_a5_dias_de_metricas(self):
        self.assertEqual(validar_dias_metricas(None), 30)
        self.assertEqual(validar_dias_metricas("7"), 7)
        self.assertEqual(validar_dias_metricas(90), 90)
        for malo in ("15", "abc", "-7", 0):
            with self.assertRaises(ValidationError):
                validar_dias_metricas(malo)

    def test_rn_a6_rango_de_fechas(self):
        validar_rango_fechas(date(2026, 1, 1), date(2026, 1, 1))
        validar_rango_fechas(None, date(2026, 1, 1))
        with self.assertRaises(ValidationError):
            validar_rango_fechas(date(2026, 2, 1), date(2026, 1, 1))
        with self.assertRaises(ValidationError):
            validar_rango_fechas(date(2024, 1, 1), date(2026, 1, 1))

    def test_rn_a7_ip_del_cliente(self):
        rf = RequestFactory()
        self.assertEqual(ip_del_request(rf.get("/", REMOTE_ADDR="1.2.3.4")), "1.2.3.4")
        self.assertEqual(ip_del_request(rf.get("/", HTTP_X_FORWARDED_FOR="9.9.9.9, 10.0.0.1", REMOTE_ADDR="10.0.0.1")), "9.9.9.9")
        self.assertIsNone(ip_del_request(None))

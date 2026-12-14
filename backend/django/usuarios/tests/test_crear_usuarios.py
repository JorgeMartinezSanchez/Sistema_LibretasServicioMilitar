from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from personas.models import Militar, Persona, Rango
from usuarios.models import Rol, Usuario


def militar(nombre, segundo, paterno, materno, rango):
    rango, _ = Rango.objects.get_or_create(nombre=rango)
    militar = Militar.objects.create(rango=rango)
    Persona.objects.create(
        militar=militar,
        primer_nombre=nombre,
        segundo_nombre=segundo,
        apellido_paterno=paterno,
        apellido_materno=materno,
    )
    return militar


def correr(*args):
    call_command("crear_usuarios", *args, stdout=StringIO())


class CrearUsuariosTests(TestCase):
    def setUp(self):
        self.coronel = militar("Ángel", "Daniel", "Choque", "Quisbert", "Coronel")
        militar("Otro", "Más", "Coronel", "Dos", "Coronel")
        self.mayor = militar("Erick", "Rodrigo", "Iriarte", "Huanca", "Mayor")
        militar("Alejandro", "Marcelo", "Rodríguez", "Yupanqui", "Sargento Primero")
        militar("Freddy", "Wilmer", "Copa", "Condori", "Suboficial Segundo")
        militar("Gonzalo", "Cristian", "Castro", "Peña", "Sargento Segundo")

    def test_sin_militares_falla_con_mensaje_claro(self):
        Militar.objects.all().delete()
        with self.assertRaises(CommandError):
            correr()

    def test_crea_una_cuenta_por_rol_vinculada_a_un_militar(self):
        correr()
        self.assertEqual(Usuario.objects.count(), len(Rol))
        for rol in Rol.values:
            usuario = Usuario.objects.get(role=rol)
            self.assertIsNotNone(usuario.militar_id)
            # El nombre sale del militar, no del rol.
            self.assertEqual(
                usuario.last_name,
                f"{usuario.militar.persona.apellido_paterno} {usuario.militar.persona.apellido_materno}",
            )
            self.assertNotIn(usuario.last_name.upper(), Rol.values)

    def test_nombre_y_correo_del_militar(self):
        correr()
        admin = Usuario.objects.get(role=Rol.ADMIN)
        self.assertEqual(admin.militar, self.coronel)
        self.assertEqual(admin.first_name, "Ángel Daniel")
        self.assertEqual(admin.last_name, "Choque Quisbert")
        self.assertEqual(admin.email, "angel.choque@servicio-militar.bo")
        self.assertTrue(admin.check_password("admin123"))

    def test_es_idempotente_y_no_pisa_la_clave_cambiada(self):
        correr()
        admin = Usuario.objects.get(role=Rol.ADMIN)
        admin.set_password("Nueva-clave-1")
        admin.save()
        correr()
        self.assertEqual(Usuario.objects.count(), len(Rol))
        admin.refresh_from_db()
        self.assertEqual(admin.militar, self.coronel)
        self.assertTrue(admin.check_password("Nueva-clave-1"))
        correr("--reiniciar-claves")
        admin.refresh_from_db()
        self.assertTrue(admin.check_password("admin123"))

    def test_convierte_el_usuario_demo_antiguo(self):
        viejo = Usuario.objects.create_user(
            username="supervisor", email="supervisor@servicio-militar.bo", password="super123",
            role=Rol.SUPERVISOR, first_name="Sara", last_name="Supervisora",
        )
        correr()
        viejo.refresh_from_db()
        self.assertEqual(viejo.militar, self.mayor)
        self.assertEqual(viejo.last_name, "Iriarte Huanca")
        self.assertEqual(viejo.email, "erick.iriarte@servicio-militar.bo")
        self.assertFalse(Usuario.objects.filter(email="supervisor@servicio-militar.bo").exists())

    def test_no_reutiliza_un_militar_de_otro_usuario(self):
        ajeno = Usuario.objects.create_user(
            username="x", email="x@x.bo", password="x", role=Rol.REGISTRADOR, militar=self.coronel,
        )
        correr()
        admin = Usuario.objects.get(role=Rol.ADMIN)
        self.assertNotEqual(admin.militar, self.coronel)
        ajeno.refresh_from_db()
        self.assertEqual(ajeno.militar, self.coronel)

    def test_revincula_la_cuenta_que_quedo_sin_militar(self):
        correr()
        admin = Usuario.objects.get(role=Rol.ADMIN)
        Usuario.objects.update(militar=None)  # lo que hace cargar_datos --forzar
        correr()
        self.assertEqual(Usuario.objects.count(), len(Rol))
        admin.refresh_from_db()
        self.assertEqual(admin.militar, self.coronel)

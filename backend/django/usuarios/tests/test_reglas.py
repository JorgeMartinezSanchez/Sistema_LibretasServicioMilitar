from django.test import TestCase
from rest_framework.exceptions import ValidationError

from usuarios.models import Rol, Usuario
from backend.django.usuarios.reglas import puede_gestionar_usuarios, puede_ver_panel, validar_cambio_de_usuario


def crear(email, role=Rol.REGISTRADOR, **extra):
    return Usuario.objects.create_user(username=email.split("@")[0], email=email, password="Clave-segura-123", role=role, **extra)


class ReglasUsuariosTests(TestCase):
    def setUp(self):
        self.admin = crear("admin@x.bo", Rol.ADMIN)
        self.supervisor = crear("super@x.bo", Rol.SUPERVISOR)
        self.registrador = crear("reg@x.bo")

    def test_rn_u1_solo_admin_activo_gestiona_usuarios(self):
        self.assertTrue(puede_gestionar_usuarios(self.admin))
        self.assertFalse(puede_gestionar_usuarios(self.supervisor))
        self.assertFalse(puede_gestionar_usuarios(self.registrador))
        self.assertFalse(puede_gestionar_usuarios(None))
        self.admin.is_active = False
        self.assertFalse(puede_gestionar_usuarios(self.admin))

    def test_rn_u2_panel_para_admin_y_supervisor(self):
        self.assertTrue(puede_ver_panel(self.admin))
        self.assertTrue(puede_ver_panel(self.supervisor))
        self.assertFalse(puede_ver_panel(self.registrador))

    def test_rn_u3_admin_no_se_quita_el_rol_ni_se_desactiva(self):
        with self.assertRaises(ValidationError):
            validar_cambio_de_usuario(self.admin, self.admin, {"role": Rol.SUPERVISOR})
        with self.assertRaises(ValidationError):
            validar_cambio_de_usuario(self.admin, self.admin, {"is_active": False})
        validar_cambio_de_usuario(self.admin, self.admin, {"first_name": "Otro"})

    def test_rn_u4_debe_quedar_un_admin_activo(self):
        otro_admin = crear("admin2@x.bo", Rol.ADMIN)
        # Hay dos admins: se puede degradar a uno.
        validar_cambio_de_usuario(self.admin, otro_admin, {"role": Rol.SUPERVISOR})
        otro_admin.role = Rol.SUPERVISOR
        otro_admin.save()
        # Un admin inactivo no cuenta: sin otro admin activo, no se puede desactivar al último.
        ultimo = self.admin
        actor = crear("admin3@x.bo", Rol.ADMIN, is_active=False)
        with self.assertRaises(ValidationError):
            validar_cambio_de_usuario(actor, ultimo, {"is_active": False})

    def test_correo_se_guarda_en_minusculas(self):
        user = crear("MAYUS@X.BO")
        self.assertEqual(user.email, "mayus@x.bo")

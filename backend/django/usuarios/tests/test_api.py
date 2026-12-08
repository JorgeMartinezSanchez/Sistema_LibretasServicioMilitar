from django.test import TestCase
from rest_framework.test import APIClient

from usuarios.models import Rol, Usuario

PASSWORD = "Clave-segura-123"


def crear(email, role=Rol.REGISTRADOR, **extra):
    return Usuario.objects.create_user(
        username=email.split("@")[0], email=email, password=PASSWORD, role=role,
        first_name=extra.pop("first_name", "Nombre"), last_name=extra.pop("last_name", "Apellido"), **extra,
    )


class AuthApiTests(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.admin = crear("admin@x.bo", Rol.ADMIN)

    def login(self, email="admin@x.bo", password=PASSWORD):
        self.client.get("/api/auth/csrf/")
        token = self.client.cookies["csrftoken"].value
        return self.client.post("/api/auth/login/", {"email": email, "password": password}, format="json", HTTP_X_CSRFTOKEN=token)

    def test_csrf_entrega_cookie(self):
        response = self.client.get("/api/auth/csrf/")
        self.assertEqual(response.status_code, 204)
        self.assertIn("csrftoken", response.cookies)

    def test_login_correcto_pone_cookie_httponly_y_devuelve_usuario(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["email"], "admin@x.bo")
        self.assertEqual(response.json()["user"]["role"], "ADMIN")
        self.assertTrue(response.cookies["access"]["httponly"])
        self.admin.refresh_from_db()
        self.assertIsNotNone(self.admin.last_login)

    def test_login_ignora_mayusculas_del_correo(self):
        self.assertEqual(self.login(email="ADMIN@X.BO").status_code, 200)

    def test_login_incorrecto_da_400_con_mensaje(self):
        response = self.login(password="mala")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["non_field_errors"], ["Correo o contraseña incorrectos."])

    def test_login_de_cuenta_inactiva_falla(self):
        crear("inactivo@x.bo", is_active=False)
        self.assertEqual(self.login(email="inactivo@x.bo").status_code, 400)

    def test_me_sin_sesion_da_401_y_con_sesion_200(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.login()
        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["full_name"], "Nombre Apellido")

    def test_post_con_cookie_exige_csrf(self):
        self.login()
        user = crear("otro@x.bo")
        sin_csrf = self.client.patch(f"/api/users/{user.id}/", {"role": "ENTREGADOR"}, format="json")
        self.assertEqual(sin_csrf.status_code, 403)
        token = self.client.cookies["csrftoken"].value
        con_csrf = self.client.patch(f"/api/users/{user.id}/", {"role": "ENTREGADOR"}, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(con_csrf.status_code, 200)

    def test_logout_borra_la_cookie(self):
        self.login()
        token = self.client.cookies["csrftoken"].value
        response = self.client.post("/api/auth/logout/", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_login_funciona_con_cookie_vencida(self):
        self.client.cookies["access"] = "token.invalido"
        self.assertEqual(self.login().status_code, 200)


class UsuariosApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = crear("admin@x.bo", Rol.ADMIN, first_name="Zoe", last_name="Admin")
        for i in range(30):
            crear(f"user{i:02d}@x.bo", Rol.ENTREGADOR if i % 2 else Rol.RECEPCIONISTA, is_active=i % 5 != 0,
                  first_name=f"Nombre{i:02d}", last_name="Quispe" if i < 3 else "Mamani")

    def setUp(self):
        self.client = APIClient()  # CSRF ya probado arriba
        self.client.force_authenticate(self.admin)

    def test_solo_admin_puede_listar(self):
        for role in (Rol.SUPERVISOR, Rol.REGISTRADOR):
            client = APIClient()
            client.force_authenticate(crear(f"{role.lower()}@x.bo", role))
            self.assertEqual(client.get("/api/users/").status_code, 403)
        self.assertEqual(APIClient().get("/api/users/").status_code, 401)

    def test_lista_paginada_en_servidor(self):
        data = self.client.get("/api/users/", {"page": 2, "page_size": 10}).json()
        self.assertEqual(data["count"], 31)
        self.assertEqual(len(data["results"]), 10)
        self.assertEqual(set(data), {"count", "next", "previous", "results"})

    def test_page_size_maximo_100(self):
        data = self.client.get("/api/users/", {"page_size": 500}).json()
        self.assertEqual(len(data["results"]), 31)

    def test_busqueda_filtros_y_orden(self):
        self.assertEqual(self.client.get("/api/users/", {"search": "quispe"}).json()["count"], 3)
        self.assertEqual(self.client.get("/api/users/", {"role": "RECEPCIONISTA"}).json()["count"], 15)
        self.assertEqual(self.client.get("/api/users/", {"is_active": "false"}).json()["count"], 6)
        nombres = [u["full_name"] for u in self.client.get("/api/users/", {"ordering": "-full_name"}).json()["results"]]
        self.assertEqual(nombres[0], "Zoe Admin")
        emails = [u["email"] for u in self.client.get("/api/users/", {"ordering": "email"}).json()["results"]]
        self.assertEqual(emails, sorted(emails))

    def test_crear_usuario(self):
        payload = {"username": "nuevo", "first_name": "Ana", "last_name": "Prueba", "email": "Nuevo@X.bo",
                   "role": "REGISTRADOR", "password": "Otra-clave-456"}
        response = self.client.post("/api/users/", payload, format="json")
        self.assertEqual(response.status_code, 201, response.json())
        self.assertEqual(response.json()["email"], "nuevo@x.bo")
        self.assertNotIn("password", response.json())
        self.assertTrue(Usuario.objects.get(email="nuevo@x.bo").check_password("Otra-clave-456"))

    def test_crear_usuario_sin_password_no_puede_entrar_con_clave(self):
        payload = {"username": "oauth", "first_name": "A", "last_name": "B", "email": "oauth@x.bo", "role": "ENTREGADOR"}
        self.assertEqual(self.client.post("/api/users/", payload, format="json").status_code, 201)
        self.assertFalse(Usuario.objects.get(email="oauth@x.bo").has_usable_password())

    def test_crear_usuario_duplicado_o_invalido_da_errores_por_campo(self):
        payload = {"username": "user00", "first_name": "", "last_name": "B", "email": "ADMIN@x.bo", "role": "GENERAL"}
        errors = self.client.post("/api/users/", payload, format="json").json()
        self.assertEqual(set(errors), {"username", "first_name", "email", "role"})

    def test_editar_rol_y_estado(self):
        user = Usuario.objects.get(email="user01@x.bo")
        response = self.client.patch(f"/api/users/{user.id}/", {"role": "SUPERVISOR", "is_active": False}, format="json")
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertEqual((user.role, user.is_active), ("SUPERVISOR", False))

    def test_no_se_puede_cambiar_email_ni_username_al_editar(self):
        user = Usuario.objects.get(email="user01@x.bo")
        self.client.patch(f"/api/users/{user.id}/", {"email": "hack@x.bo", "username": "hack"}, format="json")
        user.refresh_from_db()
        self.assertEqual(user.email, "user01@x.bo")

    def test_admin_no_puede_quitarse_su_rol(self):
        response = self.client.patch(f"/api/users/{self.admin.id}/", {"role": "SUPERVISOR"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["non_field_errors"],
            ["No puedes quitarte el rol de administrador ni desactivar tu propia cuenta."],
        )

    def test_no_hay_delete(self):
        user = Usuario.objects.get(email="user01@x.bo")
        self.assertEqual(self.client.delete(f"/api/users/{user.id}/").status_code, 405)

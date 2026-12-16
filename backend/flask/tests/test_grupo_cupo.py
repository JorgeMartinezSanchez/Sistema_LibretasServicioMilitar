import importlib
import os
import sys
import unittest
from pathlib import Path

from flask import Flask
from sqlalchemy import BigInteger, func, select
from sqlalchemy.ext.compiler import compiles


def _import_flask_app_module(submodule: str):
    """Importa módulos del backend Flask sin sombrear el paquete PyPI `flask`."""
    if __package__ and __package__.startswith("backend.flask"):
        return importlib.import_module(f"backend.flask.{submodule}")

    pkg_dir = Path(__file__).resolve().parents[1]
    if pkg_dir.name == "flask":
        repo_root = str(pkg_dir.parents[1])
        if repo_root not in sys.path:
            sys.path.insert(0, repo_root)
        return importlib.import_module(f"backend.flask.{submodule}")

    parent_dir = str(pkg_dir.parent)
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
    return importlib.import_module(f"{pkg_dir.name}.{submodule}")


extensions_mod = _import_flask_app_module("extensions")
models_mod = _import_flask_app_module("models")
grupo_repo_mod = _import_flask_app_module("repository.grupo_repository")
persona_repo_mod = _import_flask_app_module("repository.persona_repository")
solicitante_repo_mod = _import_flask_app_module("repository.solicitante_repository")
solicitante_dtos_mod = _import_flask_app_module("dtos.solicitante_dtos")
solicitante_service_mod = _import_flask_app_module("services.solicitante_service")

db = extensions_mod.db
Grupo = models_mod.Grupo
Persona = models_mod.Persona
Solicitante = models_mod.Solicitante
GrupoRepository = grupo_repo_mod.GrupoRepository
PersonaRepository = persona_repo_mod.PersonaRepository
SolicitanteRepository = solicitante_repo_mod.SolicitanteRepository
SolicitanteDTO_Input = solicitante_dtos_mod.SolicitanteDTO_Input
SolicitanteService = solicitante_service_mod.SolicitanteService


@compiles(BigInteger, "sqlite")
def _compile_big_int_sqlite(type_, compiler, **kw):
    # En SQLite solo INTEGER PRIMARY KEY es autoincremental.
    return "INTEGER"


def _create_test_app() -> Flask:
    app = Flask(__name__)
    test_db_url = os.environ.get("TEST_DATABASE_URL", "sqlite:///:memory:")
    if test_db_url.startswith("postgresql://"):
        test_db_url = test_db_url.replace("postgresql://", "postgresql+psycopg://", 1)

    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = test_db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if test_db_url.startswith("sqlite"):
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "execution_options": {"schema_translate_map": {"content": None, "public": None}},
        }

    db.init_app(app)
    return app


class GrupoCupoTests(unittest.TestCase):
    def setUp(self):
        self.app = _create_test_app()
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.grupo_repo = GrupoRepository(db.session)

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _crear_solicitante(self, indice: int) -> Solicitante:
        grupo = self.grupo_repo.obtener_disponible()
        solicitante = Solicitante(
            grupo_sanguineo="O+",
            estatura="1.72",
            edad=18,
            peso=68.5,
            grupo=grupo,
        )
        solicitante.persona = Persona(
            primer_nombre=f"Nombre{indice}",
            segundo_nombre="",
            apellido_paterno=f"Paterno{indice}",
            apellido_materno=f"Materno{indice}",
            solicitante=solicitante,
        )
        db.session.add(solicitante)
        db.session.commit()
        return solicitante

    def test_solicitante_21_crea_nuevo_grupo_por_limite_de_cupo(self):
        self.assertEqual(GrupoRepository.CUPO, 20)

        solicitantes = [self._crear_solicitante(i) for i in range(1, 21)]

        grupos_tras_20 = db.session.scalars(select(Grupo).order_by(Grupo.id)).all()
        self.assertEqual(len(grupos_tras_20), 1)
        self.assertEqual(grupos_tras_20[0].nombre, "G-1")
        self.assertTrue(all(s.grupo.nombre == "G-1" for s in solicitantes))

        solicitante_21 = self._crear_solicitante(21)

        grupos_tras_21 = db.session.scalars(select(Grupo).order_by(Grupo.id)).all()
        self.assertEqual([g.nombre for g in grupos_tras_21], ["G-1", "G-2"])
        self.assertEqual(solicitante_21.grupo.nombre, "G-2")

        conteo_a = db.session.scalar(
            select(func.count(Solicitante.id)).where(Solicitante.grupo_id == grupos_tras_21[0].id)
        )
        conteo_b = db.session.scalar(
            select(func.count(Solicitante.id)).where(Solicitante.grupo_id == grupos_tras_21[1].id)
        )
        self.assertEqual(conteo_a, 20)
        self.assertEqual(conteo_b, 1)

    def test_solicitante_service_asigna_nuevo_grupo_al_superar_cupo(self):
        servicio = SolicitanteService(
            solicitante_repo=SolicitanteRepository(db.session),
            grupo_repo=GrupoRepository(db.session),
            persona_repo=PersonaRepository(db.session),
        )

        creados = [
            servicio.create_solicitante(
                "registrador",
                SolicitanteDTO_Input(
                    primer_nombre=f"Nombre{i}",
                    segundo_nombre="",
                    apellido_paterno=f"Paterno{i}",
                    apellido_materno=f"Materno{i}",
                    grupo_sanguineo="O+",
                    estatura="1.72",
                    edad=18,
                    peso=68.5,
                ),
            )
            for i in range(1, 22)
        ]

        grupos = db.session.scalars(select(Grupo).order_by(Grupo.id)).all()
        self.assertEqual([g.nombre for g in grupos], ["G-1", "G-2"])
        self.assertTrue(all(s.grupo_id == grupos[0].id for s in creados[:20]))
        self.assertEqual(creados[20].grupo_id, grupos[1].id)


if __name__ == "__main__":
    unittest.main()

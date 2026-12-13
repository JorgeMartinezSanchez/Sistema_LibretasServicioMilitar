from flask import Flask, jsonify
from flasgger import Swagger
from .config import Config
from .errors import register_error_handlers
from .extensions import db
from .repository import (
    GrupoRepository,
    LibretaRepository,
    MilitarRepository,
    SolicitanteRepository,
    TipoLibretaRepository,
)
from .routes import libreta_bp
from .services import LibretaService

app = Flask(__name__)
app.config.from_object(Config)
swagger = Swagger(app)
db.init_app(app)
register_error_handlers(app)


def crear_libreta_service():
    """Composition root: conecta el servicio con sus repositorios y sesión."""
    session = db.session
    return LibretaService(
        libreta_repo=LibretaRepository(session),
        militar_repo=MilitarRepository(session),
        solicitante_repo=SolicitanteRepository(session),
        grupo_repo=GrupoRepository(session),
        tipo_libreta_repo=TipoLibretaRepository(session),
    )


app.extensions["libreta_service_factory"] = crear_libreta_service
app.register_blueprint(libreta_bp)

if __name__ == '__main__':
    app.run(debug=True)

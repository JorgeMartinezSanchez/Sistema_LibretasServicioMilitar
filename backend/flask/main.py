from flask import Flask, current_app, jsonify, request
from flasgger import Swagger
from .config import Config
from .errors import register_error_handlers
from .extensions import db
from .repository import (
    GrupoRepository,
    LibretaRepository,
    MilitarRepository,
    PersonaRepository,
    RangoRepository,
    SolicitanteRepository,
    TipoLibretaRepository,
)
from .routes import grupo_bp, libreta_bp, militar_bp, rango_bp, solicitante_bp, tipo_libreta_bp, usuarios_bp
from .services import (
    GrupoService,
    LibretaService,
    MilitarService,
    RangoService,
    SolicitanteService,
    TipoLibretaService,
)

app = Flask(__name__)
app.config.from_object(Config)
swagger = Swagger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "Sistema de Libretas del Servicio Militar API",
        "description": "API Flask. Usa el botón Authorize e ingresa `Bearer <JWT>` obtenido al iniciar sesión en Django.",
        "version": "1.0.0",
    },
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Escribe: Bearer <token JWT de Django>",
        }
    },
    "security": [{"Bearer": []}],
})
db.init_app(app)
register_error_handlers(app)


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")
    if origin and origin in current_app.config.get("CORS_ALLOWED_ORIGINS", []):
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-CSRFToken"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        response.headers.add("Vary", "Origin")
    return response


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


def crear_grupo_service():
    return GrupoService(GrupoRepository(db.session))


def crear_militar_service():
    session = db.session
    return MilitarService(
        militar_repo=MilitarRepository(session),
        persona_repo=PersonaRepository(session),
        rango_repo=RangoRepository(session),
    )


def crear_solicitante_service():
    session = db.session
    return SolicitanteService(
        solicitante_repo=SolicitanteRepository(session),
        grupo_repo=GrupoRepository(session),
        persona_repo=PersonaRepository(session),
    )


def crear_tipo_libreta_service():
    return TipoLibretaService(TipoLibretaRepository(db.session))


app.extensions["libreta_service_factory"] = crear_libreta_service
app.extensions["service_factories"] = {
    "libreta": crear_libreta_service,
    "grupo": crear_grupo_service,
    "militar": crear_militar_service,
    "rango": lambda: RangoService(RangoRepository(db.session)),
    "solicitante": crear_solicitante_service,
    "tipo_libreta": crear_tipo_libreta_service,
}

for blueprint in (libreta_bp, grupo_bp, militar_bp, rango_bp, solicitante_bp, tipo_libreta_bp, usuarios_bp):
    app.register_blueprint(blueprint)

if __name__ == '__main__':
    app.run(debug=True)

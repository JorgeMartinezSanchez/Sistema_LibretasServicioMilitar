from flask import Blueprint, g, jsonify, request
from werkzeug.exceptions import BadRequest

from ..auth import require_auth
from ..dtos.solicitante_dtos import SolicitanteDTO_Input
from ._utils import parse_dto, service, to_json
from ._swagger import SOLICITANTE_BODY, document

bp = Blueprint("solicitantes", __name__, url_prefix="/solicitantes")


@bp.get("/")
@document("Listar solicitantes", "Solicitantes")
@require_auth
def get_solicitantes():
    return jsonify(to_json(service("solicitante").get_solicitantes()))


@bp.get("/sin-libreta")
@document("Buscar solicitantes civiles sin libreta", "Solicitantes", query_parameters=[
    {"name": "q", "in": "query", "type": "string"},
    {"name": "page", "in": "query", "type": "integer", "default": 1},
    {"name": "page_size", "in": "query", "type": "integer", "default": 25, "maximum": 100},
])
@require_auth
def get_solicitantes_sin_libreta():
    try:
        page = int(request.args.get("page", 1))
        page_size = int(request.args.get("page_size", 25))
    except ValueError as error:
        raise BadRequest("page y page_size deben ser números enteros.") from error
    if page < 1 or page_size < 1 or page_size > 100:
        raise BadRequest("page debe ser mayor que 0 y page_size debe estar entre 1 y 100.")
    return jsonify(to_json(service("solicitante").get_solicitantes_sin_libreta(
        request.args.get("q", "").strip(), page, page_size,
    )))


@bp.get("/<int:solicitante_id>")
@document("Obtener solicitante por ID", "Solicitantes", path_parameter="solicitante_id")
@require_auth
def get_solicitante(solicitante_id: int):
    return jsonify(to_json(service("solicitante").get_solicitante(solicitante_id)))


@bp.post("/")
@document("Crear solicitante", "Solicitantes", body=SOLICITANTE_BODY, success=201)
@require_auth
def create_solicitante():
    rol = (g.current_user.role or "").lower()
    resultado = service("solicitante").create_solicitante(
        rol,
        parse_dto(SolicitanteDTO_Input),
    )
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:solicitante_id>")
@document("Actualizar solicitante", "Solicitantes", body=SOLICITANTE_BODY, path_parameter="solicitante_id")
@require_auth
def update_solicitante(solicitante_id: int):
    rol = (g.current_user.role or "").lower()
    resultado = service("solicitante").update_solicitante(
        solicitante_id,
        rol,
        parse_dto(SolicitanteDTO_Input),
    )
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:solicitante_id>")
@document("Eliminar solicitante", "Solicitantes", path_parameter="solicitante_id")
@require_auth
def delete_solicitante(solicitante_id: int):
    resultado = service("solicitante").delete_solicitante(solicitante_id)
    return jsonify(to_json(resultado)), 200

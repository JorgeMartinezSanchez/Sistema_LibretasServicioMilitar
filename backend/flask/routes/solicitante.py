from flask import Blueprint, g, jsonify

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
@document("Listar solicitantes sin libreta", "Solicitantes")
@require_auth
def get_solicitantes_sin_libreta():
    return jsonify(to_json(service("solicitante").get_solicitantes_sin_libreta()))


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
    resultado = service("solicitante").update_solicitante(
        solicitante_id,
        parse_dto(SolicitanteDTO_Input),
    )
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:solicitante_id>")
@document("Eliminar solicitante", "Solicitantes", path_parameter="solicitante_id")
@require_auth
def delete_solicitante(solicitante_id: int):
    resultado = service("solicitante").delete_solicitante(solicitante_id)
    return jsonify(to_json(resultado)), 200

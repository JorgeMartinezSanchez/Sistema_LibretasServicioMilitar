from flask import Blueprint, jsonify

from ..auth import require_auth
from ..dtos.solicitante_dtos import SolicitanteDTO_Input
from ._utils import parse_dto, service, to_json

bp = Blueprint("solicitantes", __name__, url_prefix="/solicitantes")


@bp.get("/")
@require_auth
def get_solicitantes():
    return jsonify(to_json(service("solicitante").get_solicitantes()))


@bp.get("/sin-libreta")
@require_auth
def get_solicitantes_sin_libreta():
    return jsonify(to_json(service("solicitante").get_solicitantes_sin_libreta()))


@bp.get("/<int:solicitante_id>")
@require_auth
def get_solicitante(solicitante_id: int):
    return jsonify(to_json(service("solicitante").get_solicitante(solicitante_id)))


@bp.post("/")
@require_auth
def create_solicitante():
    resultado = service("solicitante").create_solicitante(parse_dto(SolicitanteDTO_Input))
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:solicitante_id>")
@require_auth
def update_solicitante(solicitante_id: int):
    resultado = service("solicitante").update_solicitante(
        solicitante_id,
        parse_dto(SolicitanteDTO_Input),
    )
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:solicitante_id>")
@require_auth
def delete_solicitante(solicitante_id: int):
    resultado = service("solicitante").delete_solicitante(solicitante_id)
    return jsonify(to_json(resultado)), 200

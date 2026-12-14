from flask import Blueprint, jsonify

from ..auth import require_auth
from ..dtos.militar_dtos import MilitarDTO_Input
from ._utils import parse_dto, service, to_json

bp = Blueprint("militares", __name__, url_prefix="/militares")


@bp.get("/")
@require_auth
def get_militares():
    return jsonify(to_json(service("militar").get_militares()))


@bp.get("/<int:militar_id>")
@require_auth
def get_militar(militar_id: int):
    return jsonify(to_json(service("militar").get_militar(militar_id)))


@bp.post("/")
@require_auth
def create_militar():
    resultado = service("militar").create_militar(parse_dto(MilitarDTO_Input))
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:militar_id>")
@require_auth
def update_militar(militar_id: int):
    resultado = service("militar").update_militar(militar_id, parse_dto(MilitarDTO_Input))
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:militar_id>")
@require_auth
def delete_militar(militar_id: int):
    resultado = service("militar").delete_militar(militar_id)
    return jsonify(to_json(resultado)), 200

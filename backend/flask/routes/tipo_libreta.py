from flask import Blueprint, jsonify

from ..auth import require_auth
from ..dtos.tipo_libreta_dtos import TipoLibretaDTO_Input
from ._utils import parse_dto, service, to_json

bp = Blueprint("tipos_libreta", __name__, url_prefix="/tipos-libretas")


@bp.get("/")
@require_auth
def get_tipos_libreta():
    return jsonify(to_json(service("tipo_libreta").get_tipos_libreta()))


@bp.get("/<int:tipo_libreta_id>")
@require_auth
def get_tipo_libreta(tipo_libreta_id: int):
    return jsonify(to_json(service("tipo_libreta").get_tipo_libreta(tipo_libreta_id)))


@bp.post("/")
@require_auth
def create_tipo_libreta():
    resultado = service("tipo_libreta").create_tipo_libreta(parse_dto(TipoLibretaDTO_Input))
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:tipo_libreta_id>")
@require_auth
def update_tipo_libreta(tipo_libreta_id: int):
    resultado = service("tipo_libreta").update_tipo_libreta(
        tipo_libreta_id,
        parse_dto(TipoLibretaDTO_Input),
    )
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:tipo_libreta_id>")
@require_auth
def delete_tipo_libreta(tipo_libreta_id: int):
    resultado = service("tipo_libreta").delete_tipo_libreta(tipo_libreta_id)
    return jsonify(to_json(resultado)), 200

from flask import Blueprint, jsonify

from ..auth import require_auth
from ..dtos.tipo_libreta_dtos import TipoLibretaDTO_Input
from ._utils import parse_dto, service, to_json
from ._swagger import TIPO_LIBRETA_BODY, document

bp = Blueprint("tipos_libreta", __name__, url_prefix="/tipos-libretas")


@bp.get("/")
@document("Listar tipos de libreta", "Tipos de libreta")
@require_auth
def get_tipos_libreta():
    return jsonify(to_json(service("tipo_libreta").get_tipos_libreta()))


@bp.get("/<int:tipo_libreta_id>")
@document("Obtener tipo de libreta por ID", "Tipos de libreta", path_parameter="tipo_libreta_id")
@require_auth
def get_tipo_libreta(tipo_libreta_id: int):
    return jsonify(to_json(service("tipo_libreta").get_tipo_libreta(tipo_libreta_id)))


@bp.post("/")
@document("Crear tipo de libreta", "Tipos de libreta", body=TIPO_LIBRETA_BODY, success=201)
@require_auth
def create_tipo_libreta():
    resultado = service("tipo_libreta").create_tipo_libreta(parse_dto(TipoLibretaDTO_Input))
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:tipo_libreta_id>")
@document("Actualizar tipo de libreta", "Tipos de libreta", body=TIPO_LIBRETA_BODY, path_parameter="tipo_libreta_id")
@require_auth
def update_tipo_libreta(tipo_libreta_id: int):
    resultado = service("tipo_libreta").update_tipo_libreta(
        tipo_libreta_id,
        parse_dto(TipoLibretaDTO_Input),
    )
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:tipo_libreta_id>")
@document("Eliminar tipo de libreta", "Tipos de libreta", path_parameter="tipo_libreta_id")
@require_auth
def delete_tipo_libreta(tipo_libreta_id: int):
    resultado = service("tipo_libreta").delete_tipo_libreta(tipo_libreta_id)
    return jsonify(to_json(resultado)), 200

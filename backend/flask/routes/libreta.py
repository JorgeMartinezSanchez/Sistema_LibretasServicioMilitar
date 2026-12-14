from flask import Blueprint, g, jsonify, request
from werkzeug.exceptions import BadRequest

from ..auth import require_auth
from ..dtos.libreta_dtos import LibretaDTO_Input
from ..models import EstadoLibreta
from ._utils import parse_dto, service, to_json
from ._swagger import LIBRETA_BODY, document

bp = Blueprint("libretas", __name__, url_prefix="/libretas")


@bp.get("/")
@document("Listar libretas visibles para el rol autenticado", "Libretas")
@require_auth
def get_libretas():
    rol = (g.current_user.role or "").lower()
    return jsonify(to_json(service("libreta").get_libretas(rol)))


@bp.get("/<int:libreta_id>")
@document("Obtener libreta por ID", "Libretas", path_parameter="libreta_id")
@require_auth
def get_libreta(libreta_id: int):
    return jsonify(to_json(service("libreta").get_libreta(libreta_id)))


@bp.post("/")
@document("Crear libreta", "Libretas", body=LIBRETA_BODY, success=201)
@require_auth
def create_libreta():
    rol = (g.current_user.role or "").lower()
    resultado = service("libreta").create_libreta(
        rol,
        parse_dto(LibretaDTO_Input),
    )
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:libreta_id>")
@document("Actualizar libreta", "Libretas", body=LIBRETA_BODY, path_parameter="libreta_id")
@require_auth
def update_libreta(libreta_id: int):
    resultado = service("libreta").update_libreta(
        libreta_id,
        parse_dto(LibretaDTO_Input),
    )
    return jsonify(to_json(resultado))


@bp.delete("/<int:libreta_id>")
@document("Eliminar libreta", "Libretas", path_parameter="libreta_id")
@require_auth
def delete_libreta(libreta_id: int):
    resultado = service("libreta").delete_libreta(libreta_id)
    return jsonify(to_json(resultado))


@bp.patch("/<int:libreta_id>/revisado")
@document("Marcar revisada y asignar número", "Libretas", body={
    "type": "object", "required": ["numero"],
    "properties": {"numero": {"type": "string", "maxLength": 5, "example": "12345"}},
}, path_parameter="libreta_id")
@require_auth
def set_revisado_y_nro(libreta_id: int):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("numero"), str):
        raise BadRequest("El cuerpo debe incluir el campo de texto 'numero'.")
    rol = (g.current_user.role or "").lower()
    resultado = service("libreta").set_revisado_y_nro_libreta(
        libreta_id,
        payload["numero"],
        rol,
    )
    return jsonify(to_json(resultado))


@bp.patch("/<int:libreta_id>/estado")
@document("Cambiar estado de libreta", "Libretas", body={
    "type": "object", "required": ["estado"],
    "properties": {"estado": {
        "type": "string",
        "enum": [estado.value for estado in EstadoLibreta],
        "example": "enviado",
    }},
}, path_parameter="libreta_id")
@require_auth
def set_estado(libreta_id: int):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("estado"), str):
        raise BadRequest("El cuerpo debe incluir el campo de texto 'estado'.")
    try:
        estado = EstadoLibreta(payload["estado"])
    except ValueError as error:
        valores = ", ".join(estado.value for estado in EstadoLibreta)
        raise BadRequest(f"Estado inválido. Valores permitidos: {valores}.") from error
    resultado = service("libreta").set_estado(libreta_id, estado)
    return jsonify(to_json(resultado))


@bp.get("/parte")
@document("Obtener parte de libretas para el rol autenticado", "Libretas")
@require_auth
def get_parte():
    rol = (g.current_user.role or "").lower()
    return jsonify(to_json(service("libreta").get_parte(rol)))

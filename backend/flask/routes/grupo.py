from flask import Blueprint, jsonify

from ..auth import require_auth
from ..dtos.grupo_dtos import GrupoDTO_Input
from ._utils import parse_dto, service, to_json
from ._swagger import GRUPO_BODY, document

bp = Blueprint("grupos", __name__, url_prefix="/grupos")


@bp.get("/")
@document("Listar grupos", "Grupos")
@require_auth
def get_grupos():
    return jsonify(to_json(service("grupo").get_grupos()))


@bp.get("/<int:grupo_id>")
@document("Obtener grupo por ID", "Grupos", path_parameter="grupo_id")
@require_auth
def get_grupo(grupo_id: int):
    return jsonify(to_json(service("grupo").get_grupo(grupo_id)))


@bp.post("/")
@document("Crear grupo", "Grupos", body=GRUPO_BODY, success=201)
@require_auth
def create_grupo():
    resultado = service("grupo").create_grupo(parse_dto(GrupoDTO_Input))
    return jsonify(to_json(resultado)), 201


@bp.put("/<int:grupo_id>")
@document("Actualizar grupo", "Grupos", body=GRUPO_BODY, path_parameter="grupo_id")
@require_auth
def update_grupo(grupo_id: int):
    resultado = service("grupo").update_grupo(grupo_id, parse_dto(GrupoDTO_Input))
    return jsonify(to_json(resultado)), 200


@bp.delete("/<int:grupo_id>")
@document("Eliminar grupo", "Grupos", path_parameter="grupo_id")
@require_auth
def delete_grupo(grupo_id: int):
    resultado = service("grupo").delete_grupo(grupo_id)
    return jsonify(to_json(resultado)), 200

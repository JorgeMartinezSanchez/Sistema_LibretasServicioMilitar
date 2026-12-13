from flask import Blueprint, current_app, g, jsonify
from ..services import LibretaService
from ..dtos.libreta_dtos import LibretaDTO_Input, LibretaDTO_Output
from ..models import EstadoLibreta
from ..auth import require_auth

bp = Blueprint("libretas", __name__, url_prefix="/libretas")
service = LibretaService()

@bp.get("/")
@require_auth
def get_libretas(usuarioId):
    libretas = service.get_libretas(usuarioId)
    return jsonify(libretas)

@bp.post("/create")
@require_auth
def create_libreta(newLib_: LibretaDTO_Input):
    newLibreta = service.create_libreta(newLib_)
    return jsonify(newLibreta)

@bp.post("/revisado/<int:libreta_id>")
@require_auth
def set_revisado_y_nro(libreta_id, nro_libreta: str):
    Libreta = service.set_revisado_y_nro_libreta(libreta_id, nro_libreta)
    return jsonify(Libreta)

@bp.post("/update/<int:libreta_id>")
@require_auth
def set_estado(libreta_id, estado: EstadoLibreta):
    Libreta = service.set_estado(libreta_id, estado)
    return jsonify(Libreta)

@bp.post("/<int:libreta_id>")
@require_auth
def get_libreta(libreta_id):
    Libreta = service.get_libreta(libreta_id)
    return jsonify(Libreta)

@bp.post("/delete/<int:libreta_id>")
@require_auth
def get_libreta(libreta_id):
    Libreta = service.delete_libreta(libreta_id)
    return jsonify(Libreta)

@bp.post("/delete/<int:libreta_id>")
@require_auth
def get_get(libreta_id):
    Libreta = service.get_parte()
    return jsonify(Libreta)
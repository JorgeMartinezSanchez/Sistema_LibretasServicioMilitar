from flask import Blueprint, jsonify

from ..auth import require_auth
from ._utils import service, to_json
from ._swagger import document

bp = Blueprint("rangos", __name__, url_prefix="/rangos")


@bp.get("/")
@document("Listar rangos", "Rangos")
@require_auth
def get_rangos():
    return jsonify(to_json(service("rango").get_rangos()))

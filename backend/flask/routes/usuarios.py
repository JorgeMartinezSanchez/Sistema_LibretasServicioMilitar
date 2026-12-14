from flask import Blueprint, current_app, jsonify, request
import requests
from werkzeug.exceptions import BadRequest

from ._swagger import document

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")

LOGIN_BODY = {
    "type": "object",
    "required": ["email", "password"],
    "properties": {
        "email": {"type": "string", "format": "email", "example": "usuario@ejercito.bo"},
        "password": {"type": "string", "format": "password", "example": "tu-contraseña"},
    },
}


@bp.post("/login")
@document("Iniciar sesión con credenciales de Django", "Autenticación", body=LOGIN_BODY, success=200, auth_required=False)
def login():
    """Reenvía el login a Django y devuelve su cookie JWT httpOnly."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("email"), str) or not isinstance(payload.get("password"), str):
        raise BadRequest("El cuerpo debe incluir 'email' y 'password' como texto.")

    login_url = f"{current_app.config['DJANGO_API_URL']}/api/auth/login/"
    try:
        upstream = requests.post(login_url, json=payload, timeout=10)
    except requests.RequestException as error:
        current_app.logger.warning("No se pudo contactar al login de Django: %s", error)
        return jsonify(error="django_no_disponible", mensaje="No se pudo contactar al servicio de autenticación."), 503

    try:
        data = upstream.json()
    except ValueError:
        current_app.logger.error("Django devolvió una respuesta no JSON al iniciar sesión (HTTP %s).", upstream.status_code)
        return jsonify(error="respuesta_autenticacion_invalida", mensaje="El servicio de autenticación devolvió una respuesta inválida."), 502

    response = jsonify(data)
    response.status_code = upstream.status_code
    # Propaga las cookies emitidas por Django, en particular la cookie access
    # HttpOnly que require_auth valida para los demás endpoints de Flask.
    raw_headers = getattr(upstream.raw, "headers", None)
    set_cookies = raw_headers.getlist("Set-Cookie") if raw_headers is not None and hasattr(raw_headers, "getlist") else []
    for cookie in set_cookies:
        response.headers.add("Set-Cookie", cookie)
    return response

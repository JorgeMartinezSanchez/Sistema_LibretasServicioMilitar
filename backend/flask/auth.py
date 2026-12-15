from functools import wraps
from types import SimpleNamespace

import jwt
from flask import current_app, g, jsonify, request
from jwt import InvalidTokenError

from .extensions import db
from .models import UsuarioDjango


def require_auth(view):
    """Valida el JWT emitido por Django y carga el rol vigente del usuario."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        signing_key = current_app.config.get("JWT_SIGNING_KEY")
        if not signing_key:
            current_app.logger.error("JWT_SIGNING_KEY no está configurada.")
            return jsonify(error="configuracion_invalida", mensaje="Autenticación no configurada."), 500

        token = request.cookies.get("access")
        if not token:
            authorization = request.headers.get("Authorization", "")
            scheme, _, value = authorization.partition(" ")
            if scheme.lower() == "bearer":
                token = value.strip()
        if not token:
            return jsonify(error="no_autenticado", mensaje="Debes iniciar sesión."), 401

        try:
            claims = jwt.decode(token, signing_key, algorithms=["HS256"])
        except InvalidTokenError:
            return jsonify(error="token_invalido", mensaje="El token es inválido o expiró."), 401

        user_id = claims.get("user_id")
        if user_id is None:
            return jsonify(error="token_invalido", mensaje="El token no identifica un usuario."), 401

        usuario = db.session.get(UsuarioDjango, user_id)
        if usuario is None or not usuario.is_active:
            return jsonify(error="no_autenticado", mensaje="La cuenta no está activa."), 401

        # Usa el rol actual de la base, no el claim que podría haber quedado viejo.
        g.current_user = SimpleNamespace(
            id=usuario.id,
            role=usuario.role,
            email=usuario.email,
            militar_id=usuario.militar_id,
        )
        return view(*args, **kwargs)

    return wrapped

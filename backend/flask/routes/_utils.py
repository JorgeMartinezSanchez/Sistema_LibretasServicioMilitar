from dataclasses import asdict, fields, is_dataclass
from datetime import date, datetime
from enum import Enum

from flask import current_app, request
from werkzeug.exceptions import BadRequest


def service(name: str):
    factories = current_app.extensions.get("service_factories", {})
    factory = factories.get(name)
    if factory is None:
        raise RuntimeError(f"No se configuró la fábrica del servicio '{name}'.")
    return factory()


def parse_dto(dto_type, overrides=None):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequest("El cuerpo debe ser un objeto JSON.")

    allowed = {field.name for field in fields(dto_type)}
    payload.update(overrides or {})
    unknown = set(payload) - allowed
    if unknown:
        raise BadRequest(f"Campos desconocidos: {', '.join(sorted(unknown))}.")
    try:
        return dto_type(**payload)
    except TypeError as error:
        raise BadRequest(str(error)) from error


def to_json(value):
    if is_dataclass(value):
        value = asdict(value)
    if isinstance(value, dict):
        return {key: to_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_json(item) for item in value]
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value

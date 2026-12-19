from flasgger import swag_from


def document(summary, tag, body=None, path_parameter=None, success=200, auth_required=True, query_parameters=None):
    """Documenta una operación y le agrega los parámetros JSON o de ruta."""
    parameters = []
    if path_parameter:
        parameters.append({
            "name": path_parameter,
            "in": "path",
            "required": True,
            "type": "integer",
            "description": "Identificador del recurso.",
        })
    if query_parameters:
        parameters.extend(query_parameters)
    if body is not None:
        parameters.append({
            "name": "body",
            "in": "body",
            "required": True,
            "schema": body,
        })
    spec = {
        "tags": [tag],
        "summary": summary,
        "parameters": parameters,
        "responses": {
            str(success): {"description": "Operación completada."},
            "400": {"description": "Solicitud inválida o regla de negocio incumplida."},
            "401": {"description": "Falta un JWT válido."},
            "404": {"description": "El recurso solicitado no existe."},
        },
    }
    if not auth_required:
        spec["security"] = []
    return swag_from(spec)


GRUPO_BODY = {
    "type": "object",
    "required": ["nombre"],
    "properties": {"nombre": {"type": "string", "example": "A"}},
}

MILITAR_BODY = {
    "type": "object",
    "required": ["primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno", "rango"],
    "properties": {
        "primer_nombre": {"type": "string", "example": "Jorge"},
        "segundo_nombre": {"type": "string", "x-nullable": True, "example": "Luis"},
        "apellido_paterno": {"type": "string", "example": "Martinez"},
        "apellido_materno": {"type": "string", "example": "Padilla"},
        "rango": {"type": "string", "example": "Coronel"},
    },
}

SOLICITANTE_BODY = {
    "type": "object",
    "required": ["primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno", "grupo_sanguineo", "estatura", "edad", "peso", "grupo_id"],
    "properties": {
        "primer_nombre": {"type": "string", "example": "Juan"},
        "segundo_nombre": {"type": "string", "x-nullable": True, "example": "Carlos"},
        "apellido_paterno": {"type": "string", "example": "Perez"},
        "apellido_materno": {"type": "string", "example": "Lopez"},
        "grupo_sanguineo": {"type": "string", "example": "O+"},
        "estatura": {"type": "string", "example": "1.75"},
        "edad": {"type": "integer", "example": 18},
        "peso": {"type": "number", "format": "float", "example": 70.5},
        "grupo_id": {"type": "integer", "example": 1},
    },
}

TIPO_LIBRETA_BODY = {
    "type": "object",
    "required": ["nombre"],
    "properties": {"nombre": {"type": "string", "example": "Servicio militar obligatorio"}},
}

LIBRETA_BODY = {
    "type": "object",
    "required": ["solicitante_id", "militar_id", "tipo_libreta_id", "grupo_id"],
    "properties": {
        "solicitante_id": {"type": "integer", "example": 1},
        "militar_id": {"type": "integer", "example": 1},
        "tipo_libreta_id": {"type": "integer", "example": 1},
        "grupo_id": {"type": "integer", "example": 1},
    },
}

LIBRETA_CONTENIDO_BODY = {
    "type": "object",
    "required": [
        "primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno",
        "grupo_sanguineo", "estatura", "edad", "peso", "tipo_libreta_id",
    ],
    "properties": {
        "primer_nombre": {"type": "string", "example": "Juan"},
        "segundo_nombre": {"type": "string", "x-nullable": True, "example": "Carlos"},
        "apellido_paterno": {"type": "string", "example": "Perez"},
        "apellido_materno": {"type": "string", "example": "Lopez"},
        "grupo_sanguineo": {"type": "string", "example": "O+"},
        "estatura": {"type": "string", "example": "1.75"},
        "edad": {"type": "integer", "example": 18},
        "peso": {"type": "number", "format": "float", "example": 70.5},
        "tipo_libreta_id": {"type": "integer", "example": 1},
    },
}

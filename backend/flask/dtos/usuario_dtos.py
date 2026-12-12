from dataclasses import dataclass


@dataclass(frozen=True)
class UsuarioDTO:
    military_id: str
    email: str
    password: str
    rol: str
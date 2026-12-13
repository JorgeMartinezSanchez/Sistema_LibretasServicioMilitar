from dataclasses import dataclass

@dataclass(frozen=True)
class UsuarioDTO:
    id: int
    military_id: str
    username: str
    first_name: str
    last_name: str
    email: str
    password: str
    rol: str
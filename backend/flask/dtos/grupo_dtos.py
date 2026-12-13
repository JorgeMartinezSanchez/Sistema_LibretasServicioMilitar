from dataclasses import dataclass


@dataclass(frozen=True)
class GrupoDTO_Input:
    nombre: str


@dataclass(frozen=True)
class GrupoDTO_Output:
    id: int
    nombre: str
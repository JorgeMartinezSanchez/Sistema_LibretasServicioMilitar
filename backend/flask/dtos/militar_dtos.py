from dataclasses import dataclass


@dataclass(frozen=True)
class MilitarDTO_Input:
    primer_nombre: str
    segundo_nombre: str | None
    apellido_paterno: str
    apellido_materno: str
    rango: str


@dataclass(frozen=True)
class MilitarDTO_Output:
    id: int
    primer_nombre: str
    segundo_nombre: str | None
    apellido_paterno: str
    apellido_materno: str
    rango: str
from dataclasses import dataclass

@dataclass(frozen=True)
class TipoLibretaDTO_Input:
    nombre: str


@dataclass(frozen=True)
class TipoLibretaDTO_Output:
    id: int
    nombre: str

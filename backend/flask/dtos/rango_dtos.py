from dataclasses import dataclass


@dataclass(frozen=True)
class RangoDTO_Output:
    id: int
    nombre: str

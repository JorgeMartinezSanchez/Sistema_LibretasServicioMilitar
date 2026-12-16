from dataclasses import dataclass
@dataclass(frozen=True)
class SolicitanteDTO_Input:
    primer_nombre: str
    segundo_nombre: str | None
    apellido_paterno: str
    apellido_materno: str
    grupo_sanguineo: str
    estatura: str
    edad: int
    peso: float
    grupo_id: int | None = None

@dataclass(frozen=True)
class SolicitanteDTO_Output:
    id: int
    primer_nombre: str
    segundo_nombre: str
    apellido_paterno: str
    apellido_materno: str
    grupo_sanguineo: str
    estatura: str
    edad: int
    peso: float
    grupo_id: int

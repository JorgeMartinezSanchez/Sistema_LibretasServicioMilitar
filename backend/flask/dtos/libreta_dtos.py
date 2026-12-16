from dataclasses import dataclass
from datetime import date
from ..models import EstadoLibreta

@dataclass(frozen=True)
class LibretaDTO_Input:
    solicitante_id: int
    militar_id: int
    tipo_libreta_id: int

@dataclass(frozen=True)
class LibretaDTO_Input_State:
    solicitante_id: int
    militar_id: int
    tipo_libreta_id: int
    grupo_id: int 
    estado: EstadoLibreta

@dataclass(frozen=True)
class LibretaContenidoDTO_Input:
    primer_nombre: str
    segundo_nombre: str | None
    apellido_paterno: str
    apellido_materno: str
    grupo_sanguineo: str
    estatura: str
    edad: int
    peso: float
    tipo_libreta_id: int

@dataclass(frozen=True)
class LibretaDTO_Output:
    id: int
    solicitante_id: int
    tipo_libreta_id: int
    primer_nombre: str
    segundo_nombre: str
    apellido_materno: str
    apellido_paterno: str
    tipo_libreta: str
    estado: EstadoLibreta
    grupo: str
    fecha_de_estado: date
    edad: int
    estatura: str
    peso: float
    grupo_sanguineo: str

@dataclass(frozen=True)
class LibretaDTO_Output30DaysDue:
    output: LibretaDTO_Output
    isPast30DaysDue: bool | None = None
    days_remaining_30_days: int | None = None

from dataclasses import dataclass
from datetime import date
from ..models import EstadoLibreta

@dataclass(frozen=True)
class LibretaDTO_Input:
    primer_nombre: str
    segundo_nombre: str
    apellido_materno: str
    apellido_paterno: str
    tipo_libreta: str
    grupo: str

@dataclass(frozen=True)
class LibretaDTO_Output:
    id: int
    primer_nombre: str
    segundo_nombre: str
    apellido_materno: str
    apellido_paterno: str
    tipo_libreta: str
    estado: EstadoLibreta
    fecha_de_estado: date
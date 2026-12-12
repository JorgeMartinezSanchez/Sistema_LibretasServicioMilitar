from dataclasses import dataclass
from datetime import date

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
    estado: str
    fecha_de_estado: date
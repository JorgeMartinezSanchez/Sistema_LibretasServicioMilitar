from abc import ABC, abstractmethod
from datetime import date

from ...models import EstadoLibreta, Libreta, Militar, Solicitante, TipoLibreta


class LibretaState(ABC):
    def __init__(self, libreta: Libreta):
        self.modelo: Libreta = libreta

        self.id: int = libreta.id
        self.solicitante_id: int = libreta.solicitante_id
        self.tipo_libreta_id: int = libreta.tipo_libreta_id
        self.numero: str = libreta.numero
        self.militar_id: int = libreta.militar_id
        self.fecha_de_estado: date = libreta.fecha_de_estado

        self.tipo_libreta: TipoLibreta = libreta.tipo_libreta
        self.solicitante: Solicitante = libreta.solicitante
        self.militar: Militar = libreta.militar

    @property
    @abstractmethod
    def estado(self) -> EstadoLibreta:
        """Cada clase concreta define su estado."""

    @abstractmethod
    def editar(self, cambios: dict) -> Libreta:
        """Cada clase define la edicion de libretas."""

    def validar_edicion(self) -> None:
        """Lanza StatePatternError si el estado actual no permite editar."""
        self.editar({})

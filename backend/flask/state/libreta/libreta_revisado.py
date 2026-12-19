from datetime import date

from ...models import EstadoLibreta
from .libreta_estado import LibretaState
from ...errors import StatePatternError


class LibretaRevisado(LibretaState):
    estado = EstadoLibreta.REVISADO

    def editar(self, cambios):
        raise StatePatternError("No se puede editar una libreta revisada")

    def fecha_para_nuevo_estado(self, estado_nuevo: EstadoLibreta) -> date:
        if estado_nuevo == EstadoLibreta.POR_REVERTIR:
            return self.fecha_de_estado
        return super().fecha_para_nuevo_estado(estado_nuevo)

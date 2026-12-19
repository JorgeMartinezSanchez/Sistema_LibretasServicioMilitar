from ...models import EstadoLibreta
from .libreta_estado import LibretaState
from ...errors import StatePatternError

class LibretaEntregado(LibretaState):
    estado = EstadoLibreta.ENTREGADO

    def editar(self, newLibreta):
        raise StatePatternError("No se puede editar una libreta entregada")
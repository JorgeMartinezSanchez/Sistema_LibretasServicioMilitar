from ...models import EstadoLibreta
from .libreta_estado import LibretaState
from ...errors import StatePatternError

class LibretaPorRevertir(LibretaState):
    estado = EstadoLibreta.POR_REVERTIR

    def editar(self, newLibreta):
        raise StatePatternError("No se puede editar una libreta que esta por revertir")
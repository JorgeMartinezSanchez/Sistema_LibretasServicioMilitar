from ...models import EstadoLibreta
from .libreta_estado import LibretaState
from ...errors import StatePatternError

class LibretaRecibido(LibretaState):
    estado = EstadoLibreta.RECIBIDO

    def editar(self, newLibreta):
        raise StatePatternError("No se puede editar una libreta recibida")
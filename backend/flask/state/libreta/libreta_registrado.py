from ...models import EstadoLibreta
from .libreta_estado import LibretaState
from ...errors import StatePatternError

class LibretaRegistrado(LibretaState):
    estado = EstadoLibreta.REGISTRADO

    def editar(self, newLibreta):
        raise StatePatternError("No se puede editar una libreta registrada")
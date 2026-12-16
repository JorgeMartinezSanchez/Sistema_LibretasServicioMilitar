from ...models import EstadoLibreta
from .libreta_estado import LibretaState
from ...errors import StatePatternError


class LibretaRevisado(LibretaState):
    estado = EstadoLibreta.REVISADO

    def editar(self, cambios):
        raise StatePatternError("No se puede editar una libreta revisada")

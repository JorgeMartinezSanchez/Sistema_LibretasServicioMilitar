from ..models import Libreta
from .repository import Repository
from ..strategy.responsabilidad import Responsabilidad
from typing import overload

class LibretaRepository(Repository):
    model = Libreta
    default_order = (Libreta.id,)

    @overload
    def getAll(self, rspnsb: Responsabilidad) -> Libreta:
        return rspnsb.obtener_libretas()
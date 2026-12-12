from ..models import Libreta
from .repository import Repository
from ..strategy.responsabilidad import Responsabilidad
from typing import overload

class GrupoRepository(Repository):
    model = Libreta
    default_order = (Libreta.id,)
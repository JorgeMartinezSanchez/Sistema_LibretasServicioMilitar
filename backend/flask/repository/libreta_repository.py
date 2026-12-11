from ..models import Libreta
from .repository import Repository


class LibretaRepository(Repository):
    model = Libreta
    default_order = (Libreta.id,)
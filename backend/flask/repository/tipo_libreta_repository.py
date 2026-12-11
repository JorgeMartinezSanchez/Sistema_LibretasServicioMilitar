from ..models import TipoLibreta
from .repository import Repository


class TipoLibretaRepository(Repository):
    model = TipoLibreta
    default_order = (TipoLibreta.id,)
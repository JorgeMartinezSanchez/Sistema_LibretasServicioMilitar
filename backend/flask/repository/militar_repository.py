from ..models import Militar
from .repository import Repository


class MilitarRepository(Repository):
    model = Militar
    default_order = (Militar.id,)
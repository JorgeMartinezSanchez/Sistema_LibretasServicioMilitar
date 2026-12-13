from ..models import Grupo
from .repository import Repository

class GrupoRepository(Repository):
    model = Grupo
    default_order = (Grupo.id,)

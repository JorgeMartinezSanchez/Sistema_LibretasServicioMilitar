from ..models import Grupo, Solicitante
from .repository import Repository
from sqlalchemy import func, select

class GrupoRepository(Repository):
    model = Grupo
    default_order = (Grupo.id,)

    def grupoTieneMasde20Libretas(self, id) -> bool:
        total = self.session.scalar(
            select(func.count(Solicitante.id)).where(Solicitante.grupo_id == id)
        )
        return total > 20
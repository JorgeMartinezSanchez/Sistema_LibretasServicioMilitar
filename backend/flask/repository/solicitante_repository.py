from ..models import Solicitante
from .repository import Repository
from sqlalchemy import select


class SolicitanteRepository(Repository):
    model = Solicitante
    default_order = (Solicitante.id,)

    def getAllSinLibreta(self) -> list[Solicitante]:
        query = (
            select(Solicitante)
            .where(Solicitante.libreta.is_(None))
            .order_by(*self.default_order)
        )
        return self.session.scalars(query).all()

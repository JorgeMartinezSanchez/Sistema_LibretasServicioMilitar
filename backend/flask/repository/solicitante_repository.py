from ..models import Persona, Solicitante
from .repository import Repository
from sqlalchemy import select
from sqlalchemy.orm import joinedload


class SolicitanteRepository(Repository):
    model = Solicitante
    default_order = (Solicitante.id,)

    def getAll(self) -> list[Solicitante]:
        query = (
            select(Solicitante)
            .options(joinedload(Solicitante.persona))
            .order_by(*self.default_order)
        )
        return self.session.scalars(query).all()

    def getAllSinLibreta(self) -> list[Solicitante]:
        query = (
            select(Solicitante)
            .options(joinedload(Solicitante.persona))
            .where(
                Solicitante.libreta.is_(None),
                Solicitante.persona.has(Persona.militar_id.is_(None)),
            )
            .order_by(*self.default_order)
        )
        return self.session.scalars(query).all()

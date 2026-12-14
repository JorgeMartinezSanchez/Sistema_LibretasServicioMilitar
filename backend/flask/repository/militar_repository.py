from sqlalchemy import select
from sqlalchemy.orm import joinedload

from ..models import Militar
from .repository import Repository


class MilitarRepository(Repository):
    model = Militar
    default_order = (Militar.id,)

    def getAll(self) -> list[Militar]:
        query = select(Militar).options(joinedload(Militar.persona), joinedload(Militar.rango)).order_by(*self.default_order)
        return self.session.scalars(query).all()

    def getOne(self, entity_id: int) -> Militar | None:
        query = select(Militar).options(joinedload(Militar.persona), joinedload(Militar.rango)).where(Militar.id == entity_id)
        return self.session.scalar(query)

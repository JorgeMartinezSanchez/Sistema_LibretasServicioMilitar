from sqlalchemy import select

from ..models import Rango
from .repository import Repository


class RangoRepository(Repository):
    model = Rango
    default_order = (Rango.nombre,)

    def get_by_nombre(self, nombre: str) -> Rango | None:
        return self.session.scalar(select(Rango).where(Rango.nombre == nombre))

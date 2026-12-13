from ..models import Libreta
from .repository import Repository
from ..strategy.responsabilidad import Responsabilidad
from ..models import EstadoLibreta
from sqlalchemy import func, select
from ..models import TipoLibreta

class LibretaRepository(Repository):
    model = Libreta
    default_order = (Libreta.id,)

    def getAll(self, rspnsb: Responsabilidad) -> list[Libreta]:
        return rspnsb.obtener_libretas(self.session)

    def getTotalLibretasByEstadoAndType(self, tipo_libreta_nombre: str, estado: EstadoLibreta) -> int:
        query = (
            select(func.count())
            .select_from(self.model)
            .join(self.model.tipo_libreta)
            .where(
                self.model.estado == estado,
                TipoLibreta.nombre == tipo_libreta_nombre,
            )
        )
        return self.session.scalar(query) or 0

    def getTotalLibretas(self, tipo_libreta_nombre: str) -> int:
        query = (
            select(func.count())
            .select_from(self.model)
            .join(self.model.tipo_libreta)
            .where(
                TipoLibreta.nombre == tipo_libreta_nombre,
            )
        )
        return self.session.scalar(query) or 0

    def getTotalLibretasByEstado(self, estado: EstadoLibreta) -> int:
        query = (
            select(func.count())
            .select_from(self.model)
            .join(self.model.tipo_libreta)
            .where(
                self.model.estado == estado,
            )
        )
        return self.session.scalar(query) or 0
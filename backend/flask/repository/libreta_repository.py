from ..models import Libreta
from .repository import Repository
from ..strategy.responsabilidad import Responsabilidad
from ..models import EstadoLibreta
from sqlalchemy import func, select
from ..models import TipoLibreta
from ..state.libreta import LibretaState

class LibretaRepository(Repository):
    model = Libreta
    default_order = (Libreta.id,)

    def getAll(self, rspnsb: Responsabilidad, page: int | None = None, page_size: int | None = None, search: str = "") -> list[Libreta]:
        if page is None:
            return rspnsb.obtener_libretas(self.session)
        return rspnsb.obtener_libretas(self.session, page, page_size, search)

    def count_by_strategy(self, rspnsb: Responsabilidad, search: str = "") -> int:
        return rspnsb.contar_libretas(self.session, search)

    def set_revisado(self, rspnsb: Responsabilidad, libreta_id, numero_lib: str, estado_: EstadoLibreta) -> Libreta:
        return rspnsb.set_revisado(self.session, libreta_id, numero_lib, estado_)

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

    def editar_contenido(self, state: LibretaState, cambios: dict) -> Libreta:
        libreta = state.editar(cambios)
        return self.update(libreta, tipo_libreta=libreta.tipo_libreta)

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

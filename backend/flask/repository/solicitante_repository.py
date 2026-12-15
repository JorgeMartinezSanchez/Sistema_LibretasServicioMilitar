from ..models import Persona, Solicitante
from .repository import Repository
from sqlalchemy import func, or_, select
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

    def getAllSinLibreta(self, search: str = "", page: int = 1, page_size: int = 25) -> list[Solicitante]:
        query = self._sin_libreta_query(search).options(joinedload(Solicitante.persona))
        query = query.order_by(*self.default_order).offset((page - 1) * page_size).limit(page_size)
        return self.session.scalars(query).all()

    def countSinLibreta(self, search: str = "") -> int:
        return self.session.scalar(
            select(func.count(Solicitante.id)).select_from(Solicitante).where(
                ~Solicitante.libreta.has(),
                Solicitante.persona.has(Persona.militar_id.is_(None)),
                *self._filtros_busqueda(search),
            )
        ) or 0

    @staticmethod
    def _filtros_busqueda(search: str):
        return tuple(
            Solicitante.persona.has(or_(
                Persona.primer_nombre.ilike(f"%{term}%"),
                Persona.segundo_nombre.ilike(f"%{term}%"),
                Persona.apellido_paterno.ilike(f"%{term}%"),
                Persona.apellido_materno.ilike(f"%{term}%"),
            ))
            for term in search.split()
        )

    def _sin_libreta_query(self, search: str):
        return select(Solicitante).where(
            ~Solicitante.libreta.has(),
            Solicitante.persona.has(Persona.militar_id.is_(None)),
            *self._filtros_busqueda(search),
        )

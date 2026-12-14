from sqlalchemy import select

from ..models import Persona
from .repository import Repository


class PersonaRepository(Repository):
    model = Persona
    default_order = (Persona.id,)

    def get_by_militar_id(self, militar_id: int) -> Persona | None:
        query = select(Persona).where(Persona.militar_id == militar_id)
        return self.session.scalar(query)

    def get_by_solicitante_id(self, solicitante_id: int) -> Persona | None:
        query = select(Persona).where(Persona.solicitante_id == solicitante_id)
        return self.session.scalar(query)

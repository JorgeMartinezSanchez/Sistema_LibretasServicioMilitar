import logging

from ..dtos.rango_dtos import RangoDTO_Output
from ..repository import RangoRepository

logger = logging.getLogger(__name__)


class RangoService:
    def __init__(self, repo: RangoRepository):
        self.repo = repo

    def get_rangos(self) -> list[RangoDTO_Output]:
        try:
            return [RangoDTO_Output(id=rango.id, nombre=rango.nombre) for rango in self.repo.getAll()]
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener los rangos")
            raise
        finally:
            self.repo.close()

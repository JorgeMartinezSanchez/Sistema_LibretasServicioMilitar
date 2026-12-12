import logging
from decimal import Decimal

from ..dtos.libreta_dtos import LibretaDTO_Input, LibretaDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import Libreta, Solicitante
from ..repository import LibretaRepository
from ..dtos.libreta_dtos import LibretaDTO_Output
from .services import Services
from ..strategy.responsabilidad import ResponsabilidadEntregador, ResponsabilidadRecepcionista, ResponsabilidadRegistrador

logger = logging.getLogger(__name__)

class LibretaService(Services):
    def __init__(self, libreta_repo: LibretaRepository):
        super().__init__(libreta_repo)
        strategies = {
            
        }

    def get_libretas(self, user_role) -> list[LibretaDTO_Output]:
        try:
            return [self._to_dto(e) for e in self.repo.getAll(user_role)]
        finally:
            self.repo.close()

    @staticmethod
    def _to_dto(l: Libreta, s: Solicitante, tipo_libreta_in: str) -> LibretaDTO_Output:
        return LibretaDTO_Output(
            id=l.id,
            primer_nombre=s.primer_nombre,
            segundo_nombre=s.segundo_nombre,
            apellido_materno=s.apellido_materno,
            apellido_paterno=s.apellido_paterno,
            tipo_libreta=tipo_libreta_in,
            estado=l.estado,
            fecha_de_estado=l.fecha_de_estado
        )
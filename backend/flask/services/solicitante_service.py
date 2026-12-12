import logging
from decimal import Decimal

from ..dtos.libreta_dtos import LibretaDTO_Input, LibretaDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import Libreta, Militar, Solicitante
from ..repository import Repository, SolicitanteRepository
from ..dtos.solicitante_dtos import SolicitanteDTO_Input, SolicitanteDTO_Output
from .services import Services
from ..strategy.responsabilidad import Responsabilidad, ResponsabilidadRegistrador, ResponsabilidadRecepcionista, ResponsabilidadEntregador

logger = logging.getLogger(__name__)

class SolicitanteService(Services):
    def __init__(self, solicitante_repo: SolicitanteRepository):
        super().__init__(solicitante_repo)

    #def get_solicitantes_sin_libreta() -> list[SolicitanteDTO_Output]:
        
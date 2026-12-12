import logging
from decimal import Decimal

from ..dtos.libreta_dtos import LibretaDTO_Input, LibretaDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import Libreta, Militar, Solicitante
from ..repository import Repository, LibretaRepository, MilitarRepository, SolicitanteRepository
from ..dtos.libreta_dtos import LibretaDTO_Output
from .services import Services
from ..strategy.responsabilidad import Responsabilidad, ResponsabilidadRegistrador, ResponsabilidadRecepcionista, ResponsabilidadEntregador

logger = logging.getLogger(__name__)

class LibretaService(Services):
    def __init__(self, libreta_repo: LibretaRepository, militar_repo: MilitarRepository, solicitante_repo: SolicitanteRepository):
        super().__init__(libreta_repo)

        self.militar_repo: MilitarRepository = militar_repo

        self.solicitante_repo: SolicitanteRepository = solicitante_repo

        self.strategy: dict[str, Responsabilidad] = {
            "registrador": ResponsabilidadRegistrador(),
            "recepcionista": ResponsabilidadRecepcionista(),
            "entregador": ResponsabilidadEntregador()
        }

    def get_libretas(self, user_role: str) -> list[LibretaDTO_Output]:
        try:
            strategy: Responsabilidad = self.strategy.get(user_role)

            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")
            return [self._to_dto(e) for e in self.repo.getAll(strategy)]
        except BusinessRuleError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener las libretas para el rol %s", user_role)
            raise
        finally:
            self.repo.close()

    #def create_libreta(self, input_libreta: LibretaDTO_Input) -> LibretaDTO_Output:
    #    try:
    #        solicitant: Solicitante = self.militar_repo.getOne(input_libreta.solicitante_id)
    #        military: Militar = self.militar_repo.getOne(input_libreta.militar_id)
    #        new_libreta: Libreta = {
                
    #        }

    @staticmethod
    def _to_dto() -> LibretaDTO_Output:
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

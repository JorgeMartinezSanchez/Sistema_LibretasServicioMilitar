import logging
from datetime import date

from ..dtos.libreta_dtos import LibretaDTO_Input, LibretaDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import EstadoLibreta, Libreta, Militar, Solicitante, Grupo, TipoLibreta
from ..repository import (
    GrupoRepository,
    LibretaRepository,
    MilitarRepository,
    SolicitanteRepository,
    TipoLibretaRepository,
)
from .services import Services
from ..strategy.responsabilidad import (
    Responsabilidad,
    ResponsabilidadEntregador,
    ResponsabilidadRecepcionista,
    ResponsabilidadRegistrador,
)

logger = logging.getLogger(__name__)

class LibretaService(Services):
    def __init__(self, libreta_repo: LibretaRepository,
                 militar_repo: MilitarRepository, 
                 solicitante_repo: SolicitanteRepository,
                 grupo_repo: GrupoRepository,
                 tipo_libreta_repo: TipoLibretaRepository):
        super().__init__(libreta_repo)

        self.militar_repo: MilitarRepository = militar_repo

        self.solicitante_repo: SolicitanteRepository = solicitante_repo

        self.grupo_repo: GrupoRepository = grupo_repo

        self.tipo_libreta_repo: TipoLibretaRepository = tipo_libreta_repo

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

    def create_libreta(self, input_libreta: LibretaDTO_Input) -> LibretaDTO_Output:
        try:
            grupo: Grupo | None = self.grupo_repo.getOne(input_libreta.grupo_id)
            solicitante: Solicitante | None = self.solicitante_repo.getOne(input_libreta.solicitante_id)
            militar: Militar | None = self.militar_repo.getOne(input_libreta.militar_id)
            tipo_libreta: TipoLibreta | None = self.tipo_libreta_repo.getOne(input_libreta.tipo_libreta_id)

            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={input_libreta.grupo_id}.")
            if solicitante is None:
                raise NotFoundError(f"No existe el solicitante id={input_libreta.solicitante_id}.")
            if militar is None:
                raise NotFoundError(f"No existe el militar id={input_libreta.militar_id}.")
            if tipo_libreta is None:
                raise NotFoundError(f"No existe el tipo de libreta id={input_libreta.tipo_libreta_id}.")
            if solicitante.libreta is not None:
                raise BusinessRuleError(
                    f"El solicitante id={solicitante.id} ya tiene una libreta."
                )

            # Grupo pertenece a Solicitante; Libreta.grupo conserva el formato YYYY + letra.
            solicitante.grupo_id = grupo.id
            hoy = date.today()
            new_libreta = Libreta(
                solicitante=solicitante,
                militar=militar,
                tipo_libreta=tipo_libreta,
                numero="",
                fecha_de_estado=hoy,
                estado=EstadoLibreta.REGISTRADO,
                grupo=grupo.nombre,
            )

            creada = self.repo.create(new_libreta)
            self.repo.commit()
            return self._to_dto(creada)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al crear libreta para solicitante id=%s", input_libreta.solicitante_id)
            raise
        finally:
            self.repo.close()

    def set_revisado_y_nro_libreta(self, libreta_id, nro_libreta: str) -> LibretaDTO_Output:
        try:
            libreta: Libreta | None = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError("No se encontró la libreta.")

            self.repo.update(libreta, numero=nro_libreta, estado=EstadoLibreta.REVISADO)
            self.repo.commit()
            return self._to_dto(libreta)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            raise
        finally:
            self.repo.close()

    def set_estado(self, libreta_id, estado_: EstadoLibreta) -> LibretaDTO_Output:
        try:
            libreta: Libreta | None = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError("No se encontró la libreta.")

            self.repo.update(libreta, estado=estado_.value)
            self.repo.commit()
            return self._to_dto(libreta)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            raise
        finally:
            self.repo.close()

    @staticmethod
    def _to_dto(libreta: Libreta) -> LibretaDTO_Output:
        return LibretaDTO_Output(
            id=libreta.id,
            primer_nombre=libreta.solicitante.primer_nombre,
            segundo_nombre=libreta.solicitante.segundo_nombre,
            apellido_materno=libreta.solicitante.apellido_materno,
            apellido_paterno=libreta.solicitante.apellido_paterno,
            tipo_libreta=libreta.tipo_libreta.nombre,
            estado=libreta.estado,
            grupo=libreta.grupo.nombre,
            fecha_de_estado=libreta.fecha_de_estado,
        )

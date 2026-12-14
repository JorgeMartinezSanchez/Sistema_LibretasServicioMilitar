import logging

from ..models import Solicitante
from ..repository import GrupoRepository, SolicitanteRepository
from ..dtos.solicitante_dtos import SolicitanteDTO_Input, SolicitanteDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from .services import Services
from ..strategy.responsabilidad import (
    Responsabilidad,
    ResponsabilidadEntregador,
    ResponsabilidadRecepcionista,
    ResponsabilidadRegistrador,
    ResponsabilidadSupervisor
)

logger = logging.getLogger(__name__)

class SolicitanteService(Services):
    def __init__(self, solicitante_repo: SolicitanteRepository, grupo_repo: GrupoRepository):
        super().__init__(solicitante_repo)
        self.grupo_repo = grupo_repo

        self.strategy: dict[str, Responsabilidad] = {
            "registrador": ResponsabilidadRegistrador(),
            "recepcionista": ResponsabilidadRecepcionista(),
            "entregador": ResponsabilidadEntregador(),
            "supervisor": ResponsabilidadSupervisor()
        }

    def get_solicitantes_sin_libreta(self) -> list[SolicitanteDTO_Output]:
        try:
            solicitantes = self.repo.getAllSinLibreta()
            return [self._to_dto(solicitante) for solicitante in solicitantes]
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener solicitantes sin libreta")
            raise
        finally:
            self.repo.close()

    def get_solicitantes(self) -> list[SolicitanteDTO_Output]:
        try:
            solicitantes = self.repo.getAll()
            return [self._to_dto(solicitante) for solicitante in solicitantes]
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener los solicitantes")
            raise
        finally:
            self.repo.close()

    def get_solicitante(self, solicitante_id: int) -> SolicitanteDTO_Output:
        try:
            solicitante = self.repo.getOne(solicitante_id)
            if solicitante is None:
                raise NotFoundError(f"No existe el solicitante id={solicitante_id}.")
            return self._to_dto(solicitante)
        except NotFoundError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener el solicitante id=%s", solicitante_id)
            raise
        finally:
            self.repo.close()

    def create_solicitante(self, user_role, datos: SolicitanteDTO_Input) -> SolicitanteDTO_Output:
        try:
            strategy: Responsabilidad = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")
            grupo = self.grupo_repo.getOne(datos.grupo_id)
            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={datos.grupo_id}.")
            valores = self._validar_datos(datos)
            solicitante = strategy.registrar_solicitante(valores, self.repo)
            self.repo.commit()
            return self._to_dto(solicitante)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al crear el solicitante")
            raise
        finally:
            self.repo.close()

    def update_solicitante(
        self,
        solicitante_id: int,
        datos: SolicitanteDTO_Input,
    ) -> SolicitanteDTO_Output:
        try:
            solicitante = self.repo.getOne(solicitante_id)
            if solicitante is None:
                raise NotFoundError(f"No existe el solicitante id={solicitante_id}.")
            grupo = self.grupo_repo.getOne(datos.grupo_id)
            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={datos.grupo_id}.")
            self.repo.update(solicitante, **self._validar_datos(datos))
            self.repo.commit()
            return self._to_dto(solicitante)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al actualizar el solicitante id=%s", solicitante_id)
            raise
        finally:
            self.repo.close()

    def delete_solicitante(self, solicitante_id: int) -> SolicitanteDTO_Output:
        try:
            solicitante = self.repo.getOne(solicitante_id)
            if solicitante is None:
                raise NotFoundError(f"No existe el solicitante id={solicitante_id}.")
            if solicitante.libreta is not None:
                raise BusinessRuleError("No se puede eliminar un solicitante que ya tiene libreta.")
            resultado = self._to_dto(solicitante)
            self.repo.delete(solicitante)
            self.repo.commit()
            return resultado
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al eliminar el solicitante id=%s", solicitante_id)
            raise
        finally:
            self.repo.close()

    @staticmethod
    def _validar_datos(datos: SolicitanteDTO_Input) -> dict:
        valores = {
            "primer_nombre": datos.primer_nombre.strip(),
            "segundo_nombre": datos.segundo_nombre.strip() if datos.segundo_nombre else None,
            "apellido_paterno": datos.apellido_paterno.strip(),
            "apellido_materno": datos.apellido_materno.strip(),
            "grupo_sanguineo": datos.grupo_sanguineo.strip(),
            "estatura": datos.estatura.strip(),
            "edad": datos.edad,
            "peso": datos.peso,
            "grupo_id": datos.grupo_id,
        }
        obligatorios = (
            "primer_nombre", "apellido_paterno", "apellido_materno",
            "grupo_sanguineo", "estatura",
        )
        if any(not valores[campo] for campo in obligatorios):
            raise BusinessRuleError("Los nombres, apellidos, grupo sanguíneo y estatura son obligatorios.")
        if valores["edad"] < 0 or valores["peso"] < 0:
            raise BusinessRuleError("La edad y el peso no pueden ser negativos.")
        return valores

    @staticmethod
    def _to_dto(solicitante: Solicitante) -> SolicitanteDTO_Output:
        return SolicitanteDTO_Output(
            id=solicitante.id,
            primer_nombre=solicitante.primer_nombre,
            segundo_nombre=solicitante.segundo_nombre,
            apellido_paterno=solicitante.apellido_paterno,
            apellido_materno=solicitante.apellido_materno,
            grupo_sanguineo=solicitante.grupo_sanguineo,
            estatura=solicitante.estatura,
            edad=solicitante.edad,
            peso=solicitante.peso,
            grupo_id=solicitante.grupo_id,
        )

import logging

from ..dtos.tipo_libreta_dtos import TipoLibretaDTO_Input, TipoLibretaDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import TipoLibreta
from ..repository import TipoLibretaRepository
from .services import Services

logger = logging.getLogger(__name__)


class TipoLibretaService(Services):
    def __init__(self, tipo_libreta_repo: TipoLibretaRepository):
        super().__init__(tipo_libreta_repo)

    def get_tipos_libreta(self) -> list[TipoLibretaDTO_Output]:
        try:
            return [self._to_dto(tipo) for tipo in self.repo.getAll()]
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener los tipos de libreta")
            raise
        finally:
            self.repo.close()

    def get_tipo_libreta(self, tipo_libreta_id: int) -> TipoLibretaDTO_Output:
        try:
            tipo = self.repo.getOne(tipo_libreta_id)
            if tipo is None:
                raise NotFoundError(f"No existe el tipo de libreta id={tipo_libreta_id}.")
            return self._to_dto(tipo)
        except NotFoundError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener el tipo de libreta id=%s", tipo_libreta_id)
            raise
        finally:
            self.repo.close()

    def create_tipo_libreta(self, datos: TipoLibretaDTO_Input) -> TipoLibretaDTO_Output:
        try:
            nombre = self._validar_nombre(datos.nombre)
            tipo = self.repo.create(TipoLibreta(nombre=nombre))
            self.repo.commit()
            return self._to_dto(tipo)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al crear el tipo de libreta")
            raise
        finally:
            self.repo.close()

    def update_tipo_libreta(
        self,
        tipo_libreta_id: int,
        datos: TipoLibretaDTO_Input,
    ) -> TipoLibretaDTO_Output:
        try:
            tipo = self.repo.getOne(tipo_libreta_id)
            if tipo is None:
                raise NotFoundError(f"No existe el tipo de libreta id={tipo_libreta_id}.")
            self.repo.update(tipo, nombre=self._validar_nombre(datos.nombre))
            self.repo.commit()
            return self._to_dto(tipo)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al actualizar el tipo de libreta id=%s", tipo_libreta_id)
            raise
        finally:
            self.repo.close()

    def delete_tipo_libreta(self, tipo_libreta_id: int) -> TipoLibretaDTO_Output:
        try:
            tipo = self.repo.getOne(tipo_libreta_id)
            if tipo is None:
                raise NotFoundError(f"No existe el tipo de libreta id={tipo_libreta_id}.")
            if tipo.libretas:
                raise BusinessRuleError("No se puede eliminar un tipo de libreta que ya está en uso.")
            resultado = self._to_dto(tipo)
            self.repo.delete(tipo)
            self.repo.commit()
            return resultado
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al eliminar el tipo de libreta id=%s", tipo_libreta_id)
            raise
        finally:
            self.repo.close()

    @staticmethod
    def _validar_nombre(nombre: str) -> str:
        nombre = nombre.strip()
        if not nombre:
            raise BusinessRuleError("El nombre del tipo de libreta es obligatorio.")
        return nombre

    @staticmethod
    def _to_dto(tipo: TipoLibreta) -> TipoLibretaDTO_Output:
        return TipoLibretaDTO_Output(id=tipo.id, nombre=tipo.nombre)

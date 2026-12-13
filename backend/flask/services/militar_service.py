import logging

from ..dtos.militar_dtos import MilitarDTO_Input, MilitarDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import Militar
from ..repository import MilitarRepository
from .services import Services

logger = logging.getLogger(__name__)


class MilitarService(Services):
    def __init__(self, militar_repo: MilitarRepository):
        super().__init__(militar_repo)

    def get_militares(self) -> list[MilitarDTO_Output]:
        try:
            return [self._to_dto(militar) for militar in self.repo.getAll()]
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener los militares")
            raise
        finally:
            self.repo.close()

    def get_militar(self, militar_id: int) -> MilitarDTO_Output:
        try:
            militar = self.repo.getOne(militar_id)
            if militar is None:
                raise NotFoundError(f"No existe el militar id={militar_id}.")
            return self._to_dto(militar)
        except NotFoundError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener el militar id=%s", militar_id)
            raise
        finally:
            self.repo.close()

    def create_militar(self, datos: MilitarDTO_Input) -> MilitarDTO_Output:
        try:
            valores = self._validar_datos(datos)
            militar = self.repo.create(Militar(**valores))
            self.repo.commit()
            return self._to_dto(militar)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al crear el militar")
            raise
        finally:
            self.repo.close()

    def update_militar(self, militar_id: int, datos: MilitarDTO_Input) -> MilitarDTO_Output:
        try:
            militar = self.repo.getOne(militar_id)
            if militar is None:
                raise NotFoundError(f"No existe el militar id={militar_id}.")
            self.repo.update(militar, **self._validar_datos(datos))
            self.repo.commit()
            return self._to_dto(militar)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al actualizar el militar id=%s", militar_id)
            raise
        finally:
            self.repo.close()

    def delete_militar(self, militar_id: int) -> MilitarDTO_Output:
        try:
            militar = self.repo.getOne(militar_id)
            if militar is None:
                raise NotFoundError(f"No existe el militar id={militar_id}.")
            if militar.libretas:
                raise BusinessRuleError("No se puede eliminar un militar con libretas asociadas.")
            resultado = self._to_dto(militar)
            self.repo.delete(militar)
            self.repo.commit()
            return resultado
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al eliminar el militar id=%s", militar_id)
            raise
        finally:
            self.repo.close()

    @staticmethod
    def _validar_datos(datos: MilitarDTO_Input) -> dict:
        valores = {
            "primer_nombre": datos.primer_nombre.strip(),
            "segundo_nombre": datos.segundo_nombre.strip() if datos.segundo_nombre else None,
            "apellido_paterno": datos.apellido_paterno.strip(),
            "apellido_materno": datos.apellido_materno.strip(),
            "rango": datos.rango.strip(),
        }
        if any(not valores[campo] for campo in ("primer_nombre", "apellido_paterno", "apellido_materno", "rango")):
            raise BusinessRuleError("Nombre, apellidos y rango son obligatorios.")
        return valores

    @staticmethod
    def _to_dto(militar: Militar) -> MilitarDTO_Output:
        return MilitarDTO_Output(
            id=militar.id,
            primer_nombre=militar.primer_nombre,
            segundo_nombre=militar.segundo_nombre,
            apellido_paterno=militar.apellido_paterno,
            apellido_materno=militar.apellido_materno,
            rango=militar.rango,
        )

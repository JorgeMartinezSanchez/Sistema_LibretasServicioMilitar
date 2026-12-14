import logging

from ..dtos.militar_dtos import MilitarDTO_Input, MilitarDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import Militar, Persona
from ..repository import MilitarRepository, PersonaRepository, RangoRepository
from .services import Services

logger = logging.getLogger(__name__)


class MilitarService(Services):
    def __init__(
        self,
        militar_repo: MilitarRepository,
        persona_repo: PersonaRepository,
        rango_repo: RangoRepository,
    ):
        super().__init__(militar_repo)
        self.persona_repo = persona_repo
        self.rango_repo = rango_repo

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
            nombre = self._extraer_persona(valores)
            rango = self._obtener_rango(valores["rango"])
            militar = Militar(rango=rango)
            militar.persona = Persona(**nombre, militar=militar)
            militar = self.repo.create(militar)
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
            valores = self._validar_datos(datos)
            nombre = self._extraer_persona(valores)
            rango = self._obtener_rango(valores["rango"])
            persona = self.persona_repo.get_by_militar_id(militar_id)
            if persona is None:
                self.persona_repo.create(Persona(**nombre, militar=militar))
            else:
                self.persona_repo.update(persona, **nombre)
            self.repo.update(militar, rango=rango)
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
            persona = self.persona_repo.get_by_militar_id(militar_id)
            if persona is not None:
                if persona.solicitante_id is not None:
                    self.persona_repo.update(persona, militar=None)
                else:
                    self.persona_repo.delete(persona)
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
            "segundo_nombre": datos.segundo_nombre.strip() if datos.segundo_nombre else "",
            "apellido_paterno": datos.apellido_paterno.strip(),
            "apellido_materno": datos.apellido_materno.strip(),
            "rango": datos.rango.strip(),
        }
        if any(not valores[campo] for campo in ("primer_nombre", "apellido_paterno", "apellido_materno", "rango")):
            raise BusinessRuleError("Nombre, apellidos y rango son obligatorios.")
        return valores

    @staticmethod
    def _to_dto(militar: Militar) -> MilitarDTO_Output:
        persona = militar.persona
        return MilitarDTO_Output(
            id=militar.id,
            primer_nombre=persona.primer_nombre,
            segundo_nombre=persona.segundo_nombre,
            apellido_paterno=persona.apellido_paterno,
            apellido_materno=persona.apellido_materno,
            rango=militar.rango.nombre,
        )

    def _obtener_rango(self, nombre: str):
        rango = self.rango_repo.get_by_nombre(nombre)
        if rango is None:
            raise BusinessRuleError(f"No existe el rango '{nombre}'.")
        return rango

    @staticmethod
    def _extraer_persona(valores: dict) -> dict:
        return {campo: valores.pop(campo) for campo in (
            "primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno"
        )}

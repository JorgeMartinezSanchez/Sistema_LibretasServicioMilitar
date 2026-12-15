import logging

from ..dtos.grupo_dtos import GrupoDTO_Input, GrupoDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import Grupo
from ..repository import GrupoRepository
from .services import Services
import re

logger = logging.getLogger(__name__)


class GrupoService(Services):
    def __init__(self, grupo_repo: GrupoRepository):
        super().__init__(grupo_repo)

    def get_grupos(self) -> list[GrupoDTO_Output]:
        try:
            return [self._to_dto(grupo) for grupo in self.repo.getAll()]
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener los grupos")
            raise
        finally:
            self.repo.close()

    def get_grupo(self, grupo_id: int) -> GrupoDTO_Output:
        try:
            grupo = self.repo.getOne(grupo_id)
            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={grupo_id}.")
            return self._to_dto(grupo)
        except NotFoundError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener el grupo id=%s", grupo_id)
            raise
        finally:
            self.repo.close()

    def create_grupo(self) -> GrupoDTO_Output:
        try:
            group_list: list[Grupo] = self.repo.getAll()
            last_group : Grupo = group_list.pop()

            grupo_n: int = int(re.search(r"\d+", last_group.nombre).group())

            grupo = Grupo(nombre=f"G-{grupo_n + 1}")

            self.repo.create(grupo)
            self.repo.commit()
            return self._to_dto(grupo)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al crear el grupo")
            raise
        finally:
            self.repo.close()

    def update_grupo(self, grupo_id: int, datos: GrupoDTO_Input) -> GrupoDTO_Output:
        try:
            grupo = self.repo.getOne(grupo_id)
            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={grupo_id}.")
            self.repo.update(grupo, nombre=self._validar_nombre(datos.nombre))
            self.repo.commit()
            return self._to_dto(grupo)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al actualizar el grupo id=%s", grupo_id)
            raise
        finally:
            self.repo.close()

    def delete_grupo(self, grupo_id: int) -> GrupoDTO_Output:
        try:
            grupo = self.repo.getOne(grupo_id)
            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={grupo_id}.")
            if grupo.solicitantes:
                raise BusinessRuleError("No se puede eliminar un grupo que tiene solicitantes asociados.")
            resultado = self._to_dto(grupo)
            self.repo.delete(grupo)
            self.repo.commit()
            return resultado
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al eliminar el grupo id=%s", grupo_id)
            raise
        finally:
            self.repo.close()

    @staticmethod
    def _validar_nombre(nombre: str) -> str:
        nombre = nombre.strip()
        if not nombre or len(nombre) > 3:
            raise BusinessRuleError("El nombre del grupo debe tener entre 1 y 3 caracteres.")
        return nombre

    @staticmethod
    def _to_dto(grupo: Grupo) -> GrupoDTO_Output:
        return GrupoDTO_Output(id=grupo.id, nombre=grupo.nombre)

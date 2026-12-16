import logging

from ..models import Persona, Solicitante
from ..repository import GrupoRepository, PersonaRepository, SolicitanteRepository
from ..dtos.solicitante_dtos import SolicitanteDTO_Input, SolicitanteDTO_Output
from ..errors import BusinessRuleError, NotFoundError, StatePatternError, StrategyPatternError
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
    def __init__(
        self,
        solicitante_repo: SolicitanteRepository,
        grupo_repo: GrupoRepository,
        persona_repo: PersonaRepository,
    ):
        super().__init__(solicitante_repo)
        self.grupo_repo = grupo_repo
        self.persona_repo = persona_repo

        self.strategy: dict[str, Responsabilidad] = {
            "registrador": ResponsabilidadRegistrador(),
            "recepcionista": ResponsabilidadRecepcionista(),
            "entregador": ResponsabilidadEntregador(),
            "supervisor": ResponsabilidadSupervisor()
        }

    def get_solicitantes_sin_libreta(self, search: str = "", page: int = 1, page_size: int = 25) -> dict:
        try:
            total = self.repo.countSinLibreta(search)
            solicitantes = self.repo.getAllSinLibreta(search, page, page_size)
            return {
                "count": total,
                "page": page,
                "page_size": page_size,
                "results": [self._to_dto(solicitante) for solicitante in solicitantes],
            }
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
            valores = self._validar_datos(datos)
            if datos.grupo_id is None:
                grupo = self.grupo_repo.obtener_disponible()
            else:
                grupo = self.grupo_repo.getOne(datos.grupo_id)
                if grupo is None:
                    raise NotFoundError(f"No existe el grupo id={datos.grupo_id}.")
            valores["grupo_id"] = grupo.id
            nombre = self._extraer_persona(valores)
            solicitante = Solicitante(**valores)
            solicitante.persona = Persona(**nombre, solicitante=solicitante)
            solicitante = strategy.registrar_solicitante(solicitante, self.repo)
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
        user_role: str,
        datos: SolicitanteDTO_Input,
    ) -> SolicitanteDTO_Output:
        try:
            user_role = (user_role or "").strip().lower()
            strategy: Responsabilidad | None = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")

            solicitante = self.repo.getOne(solicitante_id)
            if solicitante is None:
                raise NotFoundError(f"No existe el solicitante id={solicitante_id}.")
            valores = self._validar_datos(datos)
            if datos.grupo_id is None:
                valores["grupo_id"] = solicitante.grupo_id
            else:
                grupo = self.grupo_repo.getOne(datos.grupo_id)
                if grupo is None:
                    raise NotFoundError(f"No existe el grupo id={datos.grupo_id}.")
                valores["grupo_id"] = grupo.id
            nombre = self._extraer_persona(valores)
            solicitante = strategy.editar_solicitante(self.repo, solicitante, **valores)
            persona = self.persona_repo.get_by_solicitante_id(solicitante_id)
            if persona is None:
                self.persona_repo.create(Persona(**nombre, solicitante=solicitante))
            else:
                self.persona_repo.update(persona, **nombre)
            self.repo.commit()
            return self._to_dto(solicitante)
        except (BusinessRuleError, StrategyPatternError, StatePatternError):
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
            persona = self.persona_repo.get_by_solicitante_id(solicitante_id)
            if persona is not None:
                if persona.militar_id is not None:
                    self.persona_repo.update(persona, solicitante=None)
                else:
                    self.persona_repo.delete(persona)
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
        textos = {
            "primer_nombre": datos.primer_nombre,
            "segundo_nombre": "" if datos.segundo_nombre is None else datos.segundo_nombre,
            "apellido_paterno": datos.apellido_paterno,
            "apellido_materno": datos.apellido_materno,
            "grupo_sanguineo": datos.grupo_sanguineo,
            "estatura": datos.estatura,
        }
        if any(not isinstance(valor, str) for valor in textos.values()):
            raise BusinessRuleError("Los campos de texto deben ser cadenas válidas.")

        valores = {campo: valor.strip() for campo, valor in textos.items()}
        obligatorios = (
            "primer_nombre", "apellido_paterno", "apellido_materno",
            "grupo_sanguineo", "estatura",
        )
        if any(not valores[campo] for campo in obligatorios):
            raise BusinessRuleError("Los nombres, apellidos, grupo sanguíneo y estatura son obligatorios.")

        limites = {
            "primer_nombre": 50,
            "segundo_nombre": 50,
            "apellido_paterno": 50,
            "apellido_materno": 50,
            "grupo_sanguineo": 5,
            "estatura": 10,
        }
        for campo, limite in limites.items():
            if len(valores[campo]) > limite:
                raise BusinessRuleError(f"El campo '{campo}' no puede superar {limite} caracteres.")

        if isinstance(datos.edad, bool) or not isinstance(datos.edad, int) or datos.edad < 0:
            raise BusinessRuleError("La edad debe ser un número entero mayor o igual a 0.")
        if isinstance(datos.peso, bool) or not isinstance(datos.peso, (int, float)) or datos.peso < 0:
            raise BusinessRuleError("El peso debe ser un número mayor o igual a 0.")

        valores["edad"] = datos.edad
        valores["peso"] = float(datos.peso)
        return valores

    @staticmethod
    def _to_dto(solicitante: Solicitante) -> SolicitanteDTO_Output:
        persona = solicitante.persona
        return SolicitanteDTO_Output(
            id=solicitante.id,
            primer_nombre=persona.primer_nombre,
            segundo_nombre=persona.segundo_nombre,
            apellido_paterno=persona.apellido_paterno,
            apellido_materno=persona.apellido_materno,
            grupo_sanguineo=solicitante.grupo_sanguineo,
            estatura=solicitante.estatura,
            edad=solicitante.edad,
            peso=solicitante.peso,
            grupo_id=solicitante.grupo_id,
        )

    @staticmethod
    def _extraer_persona(valores: dict) -> dict:
        return {campo: valores.pop(campo) for campo in (
            "primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno"
        )}

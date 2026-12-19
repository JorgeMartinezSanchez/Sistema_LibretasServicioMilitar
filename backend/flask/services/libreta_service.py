import logging
from datetime import date

from ..dtos.libreta_dtos import (
    LibretaContenidoDTO_Input,
    LibretaDTO_Input,
    LibretaDTO_Output,
    LibretaDTO_Output30DaysDue,
)
from ..errors import BusinessRuleError, NotFoundError, StatePatternError, StrategyPatternError
from ..models import EstadoLibreta, Libreta, Militar, Solicitante, Grupo, TipoLibreta
from ..repository import (
    GrupoRepository,
    LibretaRepository,
    MilitarRepository,
    SolicitanteRepository,
    TipoLibretaRepository,
)
from ..state.libreta import crear_estado
from .services import Services
from .grupo_services import GrupoService
from ..strategy.responsabilidad import (
    Responsabilidad,
    ResponsabilidadEntregador,
    ResponsabilidadRecepcionista,
    ResponsabilidadRegistrador,
    ResponsabilidadSupervisor
)
import re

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

        self.grupo_services: GrupoService = GrupoService(self.grupo_repo)

        self.strategy: dict[str, Responsabilidad] = {
            "registrador": ResponsabilidadRegistrador(),
            "recepcionista": ResponsabilidadRecepcionista(),
            "entregador": ResponsabilidadEntregador(),
            "supervisor": ResponsabilidadSupervisor()
        }

    def __calcular_30dias(self, libreta: Libreta) -> LibretaDTO_Output30DaysDue:
        dto_libreta = self._to_dto(libreta)
        dias_restantes = None
        vencida = None
        if dto_libreta.estado in (
            EstadoLibreta.REVISADO,
            EstadoLibreta.POR_REVERTIR,
        ):
            dias_restantes = 30 - (date.today() - dto_libreta.fecha_de_estado).days
            vencida = dias_restantes < 0
        return LibretaDTO_Output30DaysDue(
            output=dto_libreta,
            isPast30DaysDue=vencida,
            days_remaining_30_days=dias_restantes,
        )

    def get_libretas(self, user_role: str, page: int = 1, page_size: int = 50):
        try:
            user_role = (user_role or "").strip().lower()
            strategy: Responsabilidad = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")

            if user_role in ("registrador", "recepcionista", "entregador"):
                total = self.repo.count_by_strategy(strategy)
                libretas: list[Libreta] = self.repo.getAll(strategy, page, page_size)
                return {
                    "count": total,
                    "page": page,
                    "page_size": page_size,
                    "results": [
                        self.__calcular_30dias(libreta) if user_role == "entregador" else self._to_dto(libreta)
                        for libreta in libretas
                    ],
                }

            return [self._to_dto(e) for e in self.repo.getAll(strategy)]
        except BusinessRuleError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener las libretas para el rol %s", user_role)
            raise
        finally:
            self.repo.close()

    def create_libreta(self, user_role, input_libreta: LibretaDTO_Input) -> LibretaDTO_Output:
        try:
            strategy: Responsabilidad = self.strategy.get(user_role)
            grupos: list[Grupo] | None = self.grupo_repo.getAll()
            solicitante: Solicitante | None = self.solicitante_repo.getOne(input_libreta.solicitante_id)
            militar: Militar | None = self.militar_repo.getOne(input_libreta.militar_id)
            tipo_libreta: TipoLibreta | None = self.tipo_libreta_repo.getOne(input_libreta.tipo_libreta_id)

            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")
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

            
            last_group_number: int = 0
            for g in grupos:
                over20Libs = self.grupo_repo.grupoTieneMasde20Libretas(g.id)
                if over20Libs:
                    pass
                else:
                    grupo_n: int = int(re.search(r"\d+", g.nombre).group())
                    solicitante.grupo_id = g.id
                    hoy = date.today()
                    new_libreta = Libreta(
                        solicitante=solicitante,
                        militar=militar,
                        tipo_libreta=tipo_libreta,
                        numero="",
                        fecha_de_estado=hoy,
                        estado=EstadoLibreta.REGISTRADO,
                        grupo=f"G-{grupo_n}",
                    )
                    creada = strategy.registrar_libretas(new_libreta, self.repo)
                    self.repo.commit()
                    return self._to_dto(creada)

            
            new_grp = self.grupo_services.create_grupo()
            solicitante.grupo_id = grupo.id
            hoy = date.today()
            new_libreta = Libreta(
                solicitante=solicitante,
                militar=militar,
                tipo_libreta=tipo_libreta,
                numero="",
                fecha_de_estado=hoy,
                estado=EstadoLibreta.REGISTRADO,
                grupo=new_grp.nombre,
            )

            creada = strategy.registrar_libretas(new_libreta, self.repo)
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

    def get_libreta(self, libreta_id: int) -> LibretaDTO_Output:
        try:
            libreta = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError(f"No existe la libreta id={libreta_id}.")
            return self._to_dto(libreta)
        except NotFoundError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener la libreta id=%s", libreta_id)
            raise
        finally:
            self.repo.close()

    def update_libreta(self, libreta_id: int, datos: LibretaDTO_Input) -> LibretaDTO_Output:
        try:
            libreta = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError(f"No existe la libreta id={libreta_id}.")

            grupo = self.grupo_repo.getOne(datos.grupo_id)
            solicitante = self.solicitante_repo.getOne(datos.solicitante_id)
            militar = self.militar_repo.getOne(datos.militar_id)
            tipo_libreta = self.tipo_libreta_repo.getOne(datos.tipo_libreta_id)
            if grupo is None:
                raise NotFoundError(f"No existe el grupo id={datos.grupo_id}.")
            if solicitante is None:
                raise NotFoundError(f"No existe el solicitante id={datos.solicitante_id}.")
            if militar is None:
                raise NotFoundError(f"No existe el militar id={datos.militar_id}.")
            if tipo_libreta is None:
                raise NotFoundError(f"No existe el tipo de libreta id={datos.tipo_libreta_id}.")
            if solicitante.libreta is not None and solicitante.libreta.id != libreta.id:
                raise BusinessRuleError(f"El solicitante id={solicitante.id} ya tiene otra libreta.")

            solicitante.grupo_id = grupo.id
            self.repo.update(
                libreta,
                solicitante=solicitante,
                militar=militar,
                tipo_libreta=tipo_libreta,
                grupo=grupo.nombre,
            )
            self.repo.commit()
            return self._to_dto(libreta)
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al actualizar la libreta id=%s", libreta_id)
            raise
        finally:
            self.repo.close()

    def update_contenido(
        self,
        libreta_id: int,
        user_role: str,
        datos: LibretaContenidoDTO_Input,
    ) -> LibretaDTO_Output:
        """Actualiza los datos del solicitante y tipo de una libreta devuelta para corrección."""
        try:
            user_role = (user_role or "").strip().lower()
            strategy: Responsabilidad | None = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")

            libreta = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError(f"No existe la libreta id={libreta_id}.")

            if isinstance(datos.tipo_libreta_id, bool) or not isinstance(datos.tipo_libreta_id, int):
                raise BusinessRuleError("El tipo de libreta es inválido.")
            tipo_libreta = self.tipo_libreta_repo.getOne(datos.tipo_libreta_id)
            if tipo_libreta is None:
                raise NotFoundError(f"No existe el tipo de libreta id={datos.tipo_libreta_id}.")

            cambios = self._validar_contenido(datos)
            cambios["tipo_libreta"] = tipo_libreta

            estado_actual = crear_estado(libreta)
            libreta = strategy.editar_libreta(estado_actual, cambios, self.repo)
            self.repo.commit()
            return self._to_dto(libreta)
        except (BusinessRuleError, StrategyPatternError, StatePatternError):
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al editar el contenido de la libreta id=%s", libreta_id)
            raise
        finally:
            self.repo.close()

    def delete_libreta(self, libreta_id: int) -> LibretaDTO_Output:
        try:
            libreta = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError(f"No existe la libreta id={libreta_id}.")
            resultado = self._to_dto(libreta)
            self.repo.delete(libreta)
            self.repo.commit()
            return resultado
        except BusinessRuleError:
            self.repo.rollback()
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al eliminar la libreta id=%s", libreta_id)
            raise
        finally:
            self.repo.close()

    def set_revisado_y_nro_libreta(self, libreta_id, nro_libreta: str, user_role) -> LibretaDTO_Output:
        try:
            strategy: Responsabilidad = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")

            libreta: Libreta | None = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError("No se encontró la libreta.")

            if len(nro_libreta) > 5:
                raise BusinessRuleError("El número de libreta no puede superar 5 caracteres.")
            libreta = self.repo.set_revisado(
                strategy,
                libreta_id,
                nro_libreta,
                EstadoLibreta.REVISADO,
            )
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

    def set_estado(self, libreta_id, estado_: EstadoLibreta, user_role: str) -> LibretaDTO_Output:
        try:
            user_role = (user_role or "").strip().lower()
            strategy: Responsabilidad = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")

            libreta: Libreta | None = self.repo.getOne(libreta_id)
            if libreta is None:
                raise NotFoundError("No se encontró la libreta.")

            if user_role == "recepcionista":
                libreta = self.repo.set_revisado(strategy, libreta_id, libreta.numero, estado_)
            elif user_role == "entregador":
                libreta = strategy.cambiar_estado(self.repo.session, libreta_id, estado_)
            else:
                if user_role == "registrador" and estado_ != EstadoLibreta.ENVIADO:
                    raise BusinessRuleError("El registrador solo puede enviar libretas.")
                fecha_de_estado = crear_estado(libreta).fecha_para_nuevo_estado(estado_)
                libreta = self.repo.update(
                    libreta,
                    estado=estado_,
                    fecha_de_estado=fecha_de_estado,
                )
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

    def get_parte(self, user_role) -> dict[str, dict[str, int]]:
        try:
            strategy: Responsabilidad = self.strategy.get(user_role)
            if strategy is None:
                raise BusinessRuleError(f"No existe una estrategia para el rol '{user_role}'.")
            return strategy.get_parte(self.repo, self.tipo_libreta_repo)
        except BusinessRuleError:
            raise
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener crear el parte para el rol %s", user_role)
            raise
        finally:
            self.repo.close()

    @staticmethod
    def _validar_contenido(datos: LibretaContenidoDTO_Input) -> dict:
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
    def _to_dto(libreta: Libreta) -> LibretaDTO_Output:
        persona = libreta.solicitante.persona
        solicitante = libreta.solicitante
        return LibretaDTO_Output(
            id=libreta.id,
            primer_nombre=persona.primer_nombre,
            segundo_nombre=persona.segundo_nombre,
            apellido_materno=persona.apellido_materno,
            apellido_paterno=persona.apellido_paterno,
            tipo_libreta=libreta.tipo_libreta.nombre,
            estado=libreta.estado,
            grupo=libreta.grupo,
            fecha_de_estado=libreta.fecha_de_estado,
            edad=solicitante.edad,
            estatura=solicitante.estatura,
            peso=solicitante.peso,
            grupo_sanguineo=solicitante.grupo_sanguineo,
        )

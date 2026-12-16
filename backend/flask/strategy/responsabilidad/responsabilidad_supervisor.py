from __future__ import annotations

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, TipoLibreta, Solicitante
from sqlalchemy import or_
from sqlalchemy.orm import joinedload
from ...errors import StrategyPatternError
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository
  from ...repository.solicitante_repository import SolicitanteRepository
  from ...state.libreta import LibretaState

class ResponsabilidadSupervisor(Responsabilidad):

  def obtener_libretas(self, db_session):
      return db_session.query(Libreta).options(
          joinedload(Libreta.solicitante).joinedload(Solicitante.grupo),
          joinedload(Libreta.solicitante).joinedload(Solicitante.persona),
          joinedload(Libreta.tipo_libreta),
      ).all()
  
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    parte: dict[str, dict[str, int]] = {}

    tipos_de_libretas: list[TipoLibreta] = tipoLibretaRepo.getAll()

    for tl in tipos_de_libretas:
      resumen_tipo: dict[str, int] = {}
      for estado in EstadoLibreta:
        resumen_tipo[estado.value] = libretaRepo.getTotalLibretasByEstadoAndType(
            tl.nombre,
            estado,
        )
      resumen_tipo["total"] = libretaRepo.getTotalLibretas(tl.nombre)
      parte[tl.nombre] = resumen_tipo

    resumen_total: dict[str, int] = {}
    for estado in EstadoLibreta:
      resumen_total[estado.value] = libretaRepo.getTotalLibretasByEstado(estado)
    resumen_total["total"] = sum(resumen_total.values())
    parte["total"] = resumen_total

    return parte

  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo set_revisado no corresponde a Supervisador.")

  def registrar_libretas(
      self,
      new_libreta: Libreta,
      repoLibreta: LibretaRepository
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo registrar_libretas no corresponde a Supervisador.")

  def registrar_solicitante(
      self,
      new_solicitante: Solicitante,
      repoSolicitante: SolicitanteRepository
  ):
    raise StrategyPatternError("Metodo registrar_solicitante no corresponde a Supervisador.")

  def editar_libreta(
      self,
      estado_actual: LibretaState,
      cambios: dict,
      repoLibreta: LibretaRepository,
  ) -> Libreta:
    raise StrategyPatternError("Metodo editar_libreta no corresponde a Supervisador.")

  def editar_solicitante(
      self,
      repoSolicitante: SolicitanteRepository,
      solicitante: Solicitante,
      **cambios,
  ) -> Solicitante:
    raise StrategyPatternError("Metodo editar_solicitante no corresponde a Supervisador.")

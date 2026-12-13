from __future__ import annotations

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, TipoLibreta
from sqlalchemy import or_
from ...errors import StrategyPatternError
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository

class ResponsabilidadSupervisor(Responsabilidad):

  def obtener_libretas(self, db_session):
    return db_session.query(Libreta).all()

  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    parte: dict[str, dict[str, int]] = {}

    tipos_de_libretas: list[TipoLibreta] | None = tipoLibretaRepo.getAll()
    
    for tl in tipos_de_libretas:
      for estado in EstadoLibreta:
        tl_estado_total: int = libretaRepo.getTotalLibretasByEstadoAndType(tl.nombre, estado)
        parte[tl.nombre] = {estado.value: tl_estado_total}

    for tl in parte.keys():
      tl_total: int = libretaRepo.getTotalLibretas(tl)
      parte[tl] = {"total": tl_total}

    for estado in EstadoLibreta:
      estado_total: int = libretaRepo.getTotalLibretasByEstado(estado)
      parte["total"] = {estado.value: estado_total}

    return parte

  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo \"set_revisado\" no corresponde a Supervisador.")
    
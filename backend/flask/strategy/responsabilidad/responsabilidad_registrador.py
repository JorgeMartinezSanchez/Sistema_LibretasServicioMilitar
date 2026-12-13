from __future__ import annotations

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta
from sqlalchemy import or_
from ...errors import StrategyPatternError
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository

class ResponsabilidadRegistrador(Responsabilidad):

  def obtener_libretas(self, db_session):
    return db_session.query(Libreta).filter(
            or_(
                Libreta.estado == EstadoLibreta.REGISTRADO,
                Libreta.estado == EstadoLibreta.ENVIADO,
            )
        ).all()
  
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    raise StrategyPatternError("Metodo \"get_parte\" no corresponde a Registrador.")

  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo \"set_revisado\" no corresponde a Registrador.")

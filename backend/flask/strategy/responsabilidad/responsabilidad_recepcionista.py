from __future__ import annotations

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, Solicitante
from sqlalchemy import or_
from sqlalchemy.orm import joinedload
from ...errors import StrategyPatternError
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository
  from ...repository.solicitante_repository import SolicitanteRepository

class ResponsabilidadRecepcionista(Responsabilidad):

  def obtener_libretas(self, db_session):
    return db_session.query(Libreta).options(
            joinedload(Libreta.solicitante).joinedload(Solicitante.persona)
        ).filter(
            or_(
                Libreta.estado == EstadoLibreta.RECIBIDO,
                Libreta.estado == EstadoLibreta.DEVUELTO_PARA_CORRECCION,
                Libreta.estado == EstadoLibreta.REVISADO,
            )
        ).all()
  
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    raise StrategyPatternError("Metodo get_parte no corresponde a Recepcionista.")

  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
      libreta = db_session.get(Libreta, libreta_id)
      if libreta is None:
          return None

      libreta.numero = numero_libreta
      libreta.estado = estado
      db_session.flush()
      return libreta

  def registrar_libretas(
      self,
      new_libreta: Libreta,
      repoLibreta: LibretaRepository
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo registrar no corresponde a Recepcionista.")

  def registrar_solicitante(
      self,
      new_solicitante: Solicitante,
      repoSolicitante: SolicitanteRepository
  ):
    raise StrategyPatternError("Metodo registrar_solicitante no corresponde a Recepcionista")

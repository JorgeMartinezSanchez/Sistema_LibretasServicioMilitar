from __future__ import annotations

from ...dtos.solicitante_dtos import SolicitanteDTO_Input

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

class ResponsabilidadRegistrador(Responsabilidad):

  def obtener_libretas(self, db_session):
    return db_session.query(Libreta).options(
            joinedload(Libreta.solicitante).joinedload(Solicitante.persona)
        ).filter(
            or_(
                Libreta.estado == EstadoLibreta.REGISTRADO,
                Libreta.estado == EstadoLibreta.ENVIADO,
            )
        ).all()
  
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    raise StrategyPatternError("Metodo get_parte no corresponde a Registrador.")

  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo set_revisado no corresponde a Registrador.")

  def registrar_libretas(
      self,
      new_libreta: Libreta,
      repoLibreta: LibretaRepository
  ) -> Libreta | None:
    return repoLibreta.create(new_libreta)

  def registrar_solicitante(
      self,
      new_solicitante: Solicitante,
      repoSolicitante: SolicitanteRepository
  ):
    return repoSolicitante.create(new_solicitante)

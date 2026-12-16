from __future__ import annotations

from datetime import date

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, Solicitante
from ...errors import BusinessRuleError, StrategyPatternError
from sqlalchemy import or_
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository
  from ...repository.solicitante_repository import SolicitanteRepository
  from ...state.libreta import LibretaState

class ResponsabilidadEntregador(Responsabilidad):

  def _consulta_libretas(self, db_session, search: str = ""):
    query = db_session.query(Libreta).filter(
            or_(
                Libreta.estado == EstadoLibreta.REVISADO,
                Libreta.estado == EstadoLibreta.ENTREGADO,
                Libreta.estado == EstadoLibreta.POR_REVERTIR,
                Libreta.estado == EstadoLibreta.REVERTIDO,
            )
        )
    return self._filtrar_por_nombre(query, search)

  def obtener_libretas(self, db_session, page=None, page_size=None, search: str = ""):
    query = self._consulta_libretas(db_session, search).options(
            joinedload(Libreta.solicitante).joinedload(Solicitante.grupo),
            joinedload(Libreta.solicitante).joinedload(Solicitante.persona),
            joinedload(Libreta.tipo_libreta),
        ).order_by(Libreta.id)
    if page is not None:
      query = query.offset((page - 1) * page_size).limit(page_size)
    return query.all()

  def contar_libretas(self, db_session, search: str = ""):
    return self._consulta_libretas(db_session, search).with_entities(func.count(Libreta.id)).scalar() or 0

  def cambiar_estado(self, db_session, libreta_id: int, estado: EstadoLibreta) -> Libreta | None:
    libreta = db_session.get(Libreta, libreta_id)
    if libreta is None:
      return None
    if estado == EstadoLibreta.ENTREGADO:
      if libreta.estado not in (EstadoLibreta.REVISADO, EstadoLibreta.POR_REVERTIR):
        raise BusinessRuleError("Solo se pueden entregar libretas revisadas o por revertir.")
    elif estado == EstadoLibreta.POR_REVERTIR:
      if libreta.estado != EstadoLibreta.REVISADO:
        raise BusinessRuleError("Solo se pueden marcar por revertir libretas en estado revisado.")
    elif estado == EstadoLibreta.REVERTIDO:
      if libreta.estado != EstadoLibreta.POR_REVERTIR:
        raise BusinessRuleError("Solo se pueden revertir definitivamente libretas en estado por revertir.")
    else:
      raise BusinessRuleError("El entregador solo puede entregar, marcar por revertir o revertir libretas.")
    libreta.estado = estado
    libreta.fecha_de_estado = date.today()
    db_session.flush()
    return libreta

  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    raise StrategyPatternError("Metodo get_parte no corresponde a Entregador.")

  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo set_revisado no corresponde a Entregador.")

  def registrar_libretas(
      self,
      new_libreta: Libreta,
      repoLibreta: LibretaRepository
  ) -> Libreta | None:
    raise StrategyPatternError("Metodo registrar_libretas no corresponde a Entregador.")

  def registrar_solicitante(
      self,
      new_solicitante: Solicitante,
      repoSolicitante: SolicitanteRepository
  ):
    raise StrategyPatternError("Metodo registrar_solicitante no corresponde a Entregador")

  def editar_libreta(
      self,
      estado_actual: LibretaState,
      cambios: dict,
      repoLibreta: LibretaRepository,
  ) -> Libreta:
    raise StrategyPatternError("Metodo editar_libreta no corresponde a Entregador.")

  def editar_solicitante(
      self,
      repoSolicitante: SolicitanteRepository,
      solicitante: Solicitante,
      **cambios,
  ) -> Solicitante:
    raise StrategyPatternError("Metodo editar_solicitante no corresponde a Entregador.")

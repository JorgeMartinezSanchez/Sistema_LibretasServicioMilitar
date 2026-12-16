from __future__ import annotations

from datetime import date

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, Solicitante
from ...errors import BusinessRuleError, StrategyPatternError
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository
  from ...repository.solicitante_repository import SolicitanteRepository
  from ...state.libreta import LibretaState

class ResponsabilidadRecepcionista(Responsabilidad):

  def _consulta_libretas(self, db_session, search: str = ""):
    query = db_session.query(Libreta).filter(
        or_(
            Libreta.estado == EstadoLibreta.ENVIADO,
            Libreta.estado == EstadoLibreta.RECIBIDO,
            Libreta.estado == EstadoLibreta.DEVUELTO_PARA_CORRECCION,
            Libreta.estado == EstadoLibreta.REVISADO,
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
      if estado not in (
          EstadoLibreta.RECIBIDO,
          EstadoLibreta.REVISADO,
          EstadoLibreta.DEVUELTO_PARA_CORRECCION,
      ):
          raise BusinessRuleError(
              "La recepcionista solo puede marcar la libreta como recibida, revisada o devuelta para corrección."
          )
      # Para pasar a RECIBIDO, la libreta debe venir de ENVIADO (o del estado previo que definas)
      if estado == EstadoLibreta.RECIBIDO and libreta.estado not in (
          EstadoLibreta.ENVIADO,
      ):
          raise BusinessRuleError("Solo se pueden recibir libretas que estén en estado enviado.")
      if estado in (EstadoLibreta.REVISADO, EstadoLibreta.DEVUELTO_PARA_CORRECCION) and libreta.estado != EstadoLibreta.RECIBIDO:
          raise BusinessRuleError("Solo se pueden revisar libretas que estén en estado recibido.")

      libreta.numero = numero_libreta
      libreta.estado = estado
      libreta.fecha_de_estado = date.today()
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

  def editar_libreta(
      self,
      estado_actual: LibretaState,
      cambios: dict,
      repoLibreta: LibretaRepository,
  ) -> Libreta:
    raise StrategyPatternError("Metodo editar_libreta no corresponde a Recepcionista.")

  def editar_solicitante(
      self,
      repoSolicitante: SolicitanteRepository,
      solicitante: Solicitante,
      **cambios,
  ) -> Solicitante:
    raise StrategyPatternError("Metodo editar_solicitante no corresponde a Recepcionista.")

from __future__ import annotations

from ...dtos.solicitante_dtos import SolicitanteDTO_Input

from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, Solicitante
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload
from ...errors import StrategyPatternError
from ...state.libreta import crear_estado
from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from ...repository.libreta_repository import LibretaRepository
  from ...repository.tipo_libreta_repository import TipoLibretaRepository
  from ...repository.solicitante_repository import SolicitanteRepository
  from ...state.libreta import LibretaState

class ResponsabilidadRegistrador(Responsabilidad):

  def _consulta_libretas(self, db_session, search: str = ""):
    query = db_session.query(Libreta).filter(
            or_(
                Libreta.estado == EstadoLibreta.DEVUELTO_PARA_CORRECCION,
                Libreta.estado == EstadoLibreta.REGISTRADO,
                Libreta.estado == EstadoLibreta.ENVIADO,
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

  def editar_libreta(
      self,
      estado_actual: LibretaState,
      cambios: dict,
      repoLibreta: LibretaRepository,
  ) -> Libreta:
    return repoLibreta.editar_contenido(estado_actual, cambios)

  def editar_solicitante(
      self,
      repo_solicitante: SolicitanteRepository,
      solicitante: Solicitante,
      **cambios,
  ) -> Solicitante:
    if solicitante.libreta is not None:
      crear_estado(solicitante.libreta).validar_edicion()
    return repo_solicitante.update(solicitante, **cambios)
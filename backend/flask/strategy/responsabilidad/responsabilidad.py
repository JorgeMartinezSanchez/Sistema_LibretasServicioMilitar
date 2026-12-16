from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from sqlalchemy import and_, or_

from ...models import EstadoLibreta, Libreta, Persona, Solicitante

if TYPE_CHECKING:
    from ...repository.libreta_repository import LibretaRepository
    from ...repository.tipo_libreta_repository import TipoLibretaRepository
    from ...repository.solicitante_repository import SolicitanteRepository
    from ...state.libreta import LibretaState

class Responsabilidad(ABC):

  @staticmethod
  def _filtrar_por_nombre(query, search: str = ""):
    terms = (search or "").split()
    if not terms:
      return query
    return query.filter(
        Libreta.solicitante.has(
            Solicitante.persona.has(
                and_(*(
                    or_(
                        Persona.primer_nombre.ilike(f"%{term}%"),
                        Persona.segundo_nombre.ilike(f"%{term}%"),
                        Persona.apellido_paterno.ilike(f"%{term}%"),
                        Persona.apellido_materno.ilike(f"%{term}%"),
                    )
                    for term in terms
                ))
            )
        )
    )

  @abstractmethod
  def obtener_libretas(self, db_session) -> list[Libreta]:
    pass

  @abstractmethod
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    pass

  @abstractmethod
  def set_revisado(
      self,
      db_session,
      libreta_id: int,
      numero_libreta: str,
      estado: EstadoLibreta,
  ) -> Libreta | None:
    pass

  @abstractmethod
  def registrar_libretas(
      self,
      new_libreta: Libreta
  ) -> Libreta | None:
    pass

  @abstractmethod
  def registrar_solicitante(
      self,
      new_solicitante: Solicitante,
      repoSolicitante: SolicitanteRepository
  ) -> Solicitante | None:
    pass

  @abstractmethod
  def editar_solicitante(
      self,
      repoSolicitante: SolicitanteRepository,
      solicitante: Solicitante,
      **cambios,
  ) -> Solicitante:
    pass

  @abstractmethod
  def editar_libreta(
      self,
      estado_actual: LibretaState,
      cambios: dict,
      repoLibreta: LibretaRepository,
  ) -> Libreta:
    pass

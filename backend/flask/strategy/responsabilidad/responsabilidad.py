from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from ...models import Libreta, EstadoLibreta

if TYPE_CHECKING:
    from ...repository.libreta_repository import LibretaRepository
    from ...repository.tipo_libreta_repository import TipoLibretaRepository

class Responsabilidad(ABC):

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

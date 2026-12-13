from abc import ABC, abstractmethod
from ...models import Libreta, EstadoLibreta
from ...repository import LibretaRepository, TipoLibretaRepository

class Responsabilidad(ABC):

  @abstractmethod
  def obtener_libretas(self, db_session) -> list[Libreta]:
    pass

  @abstractmethod
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    pass
from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta
from sqlalchemy import or_
from ...repository import LibretaRepository, TipoLibretaRepository
from ...errors import StrategyPatternError

class ResponsabilidadRecepcionista(Responsabilidad):

  def obtener_libretas(self, db_session):
    return db_session.query(Libreta).filter(
            or_(
                Libreta.estado == EstadoLibreta.RECIBIDO,
                Libreta.estado == EstadoLibreta.DEVUELTO_PARA_CORRECCION,
                Libreta.estado == EstadoLibreta.REVISADO,
            )
        ).all()
  
  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    raise StrategyPatternError("Metodo \"get_parte\" no corresponde a Recepcionista.")
from .responsabilidad import Responsabilidad
from ...models import EstadoLibreta, Libreta, TipoLibreta
from ...repository import LibretaRepository, TipoLibretaRepository
from sqlalchemy import or_

class ResponsabilidadSupervisor(Responsabilidad):

  def obtener_libretas(self, db_session):
    return db_session.query(Libreta).all()

  def get_parte(self,
                libretaRepo: LibretaRepository,
                tipoLibretaRepo: TipoLibretaRepository) -> dict[str, dict[str, int]]:
    parte: dict[str, dict[str, int]] = {}

    tipos_de_libretas: list[TipoLibreta] | None = tipoLibretaRepo.getAll()
    
    for tl in tipos_de_libretas:
      for estado in EstadoLibreta:
        tl_estado_total: int = libretaRepo.getTotalLibretasByEstadoAndType(tl.nombre, estado)
        parte[tl.nombre] = {estado.value: tl_estado_total}

    for tl in parte.keys():
      tl_total: int = libretaRepo.getTotalLibretas(tl)
      parte[tl] = {"total": tl_total}

    for estado in EstadoLibreta:
      estado_total: int = libretaRepo.getTotalLibretasByEstado(estado)
      parte["total"] = {estado.value: estado_total}

    return parte

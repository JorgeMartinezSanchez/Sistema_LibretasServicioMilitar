from responsabilidad import Responsabilidad
from flask_sqlalchemy import SQLAlchemy
from ...models import Libreta
from sqlalchemy import or_

class ResponsabilidadRecepcionista(Responsabilidad):

  def obtener_libretas(self, db_session: SQLAlchemy):
    return db_session.query(Libreta).filter(
            or_(
                Libreta.estado == "recibido",
                Libreta.estado == "devuelto_para_correccion",
                Libreta.estado == "revision",
            )
        ).all()
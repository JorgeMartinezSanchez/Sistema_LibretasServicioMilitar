from responsabilidad import Responsabilidad
from flask_sqlalchemy import SQLAlchemy
from ...models import Libreta
from sqlalchemy import or_

class ResponsabilidadRegistrador(Responsabilidad):

  def obtener_libretas(self, db_session: SQLAlchemy):
    return db_session.query(Libreta).filter(
            or_(
                Libreta.estado == "registrado",
                Libreta.estado == "enviado"
            )
        ).all()
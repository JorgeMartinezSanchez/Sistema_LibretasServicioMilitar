from abc import ABC, abstractmethod
from flask_sqlalchemy import SQLAlchemy

class Responsabilidad(ABC):

  @abstractmethod
  def obtener_libretas(self, db_session: SQLAlchemy):
    pass
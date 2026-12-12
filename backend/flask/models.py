# from flask_sqlalchemy import SQLAlchemy
from .extensions import db
import enum
from sqlalchemy import Enum

class EstadoLibreta(enum.Enum):
    REGISTRADO = 'registrado'
    ENVIADO = 'enviado'
    RECIBIDO = 'recibido'
    DEVUELTO_PARA_CORRECCION = 'devuelto_para_correccion'
    REVISADO = 'revisado'
    ENTREGADO = 'entregado'
    POR_REVERTIR = 'por_revertir'
    REVERTIDO = 'revertido'

class Solicitante(db.Model):
    __tablename__ = "solicitante"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    primer_nombre = db.Column(db.String(100), nullable=False)
    segundo_nombre = db.Column(db.String(100), nullable=True)
    apellido_paterno = db.Column(db.String(100), nullable=False)
    apellido_materno = db.Column(db.String(100), nullable=False)
    grupo_sanguineo = db.Column(db.String(7), nullable=False)
    estatura = db.Column(db.String(7), nullable=False)
    edad = db.Column(db.Integer, nullable=False)
    peso = db.Column(db.String(7), nullable=False)

class Militar(db.Model):
    __tablename__ = "militar"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    primer_nombre = db.Column(db.String(100), nullable=False)
    segundo_nombre = db.Column(db.String(100), nullable=True)
    apellido_paterno = db.Column(db.String(100), nullable=False)
    apellido_materno = db.Column(db.String(100), nullable=False)
    rango = db.Column(db.String(40), nullable=False)

class TipoLibreta(db.Model):
    __tablename__ = "tipo_libreta"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

class Libreta(db.Model):
    __tablename__ = "libreta"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    tipo_libreta_id = db.Column(
        db.Integer,
        db.ForeignKey("content.tipo_libreta.id"),
        nullable=False,
    )
    fecha_de_estado = db.Column(db.Date, nullable=False)
    estado = db.Column(
        Enum(EstadoLibreta), 
        default=EstadoLibreta.REGISTRADO,
        nullable=False
    )

    tipo_libreta = db.relationship("TipoLibreta", backref="libretas")

"""Usuarios de Django"""

class UsuarioDjango(db.Model):
    __tablename__ = "usuarios_usuario"
    __table_args__ = {"schema": "public"}

    id = db.Column(db.BigInteger, primary_key=True)
    first_name = db.Column(db.String(150))
    last_name = db.Column(db.String(150))
    username = db.Column(db.String(150))
    email = db.Column(db.String(254))
    role = db.Column(db.String(20))
    is_active = db.Column(db.Boolean)
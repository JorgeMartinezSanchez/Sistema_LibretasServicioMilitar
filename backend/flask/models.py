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

class Grupo(db.Model):
    __tablename__ = "grupo"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(3), nullable=False)

    solicitantes = db.relationship("Solicitante", back_populates="grupo")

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
    peso = db.Column(db.Float, nullable=False)
    grupo_id = db.Column(
        db.Integer,
        db.ForeignKey("content.grupo.id"),
        nullable=False,
    )

    grupo = db.relationship("Grupo", back_populates="solicitantes")
    libreta = db.relationship("Libreta", back_populates="solicitante", uselist=False)

class Militar(db.Model):
    __tablename__ = "militar"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    primer_nombre = db.Column(db.String(100), nullable=False)
    segundo_nombre = db.Column(db.String(100), nullable=True)
    apellido_paterno = db.Column(db.String(100), nullable=False)
    apellido_materno = db.Column(db.String(100), nullable=False)
    rango = db.Column(db.String(40), nullable=False)

    libretas = db.relationship("Libreta", back_populates="militar")

class TipoLibreta(db.Model):
    __tablename__ = "tipo_libreta"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

class Libreta(db.Model):
    __tablename__ = "libreta"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.Integer, primary_key=True)
    solicitante_id = db.Column(
        db.Integer,
        db.ForeignKey("content.solicitante.id"),
        nullable=False,
        unique=True,
    )
    tipo_libreta_id = db.Column(
        db.Integer,
        db.ForeignKey("content.tipo_libreta.id"),
        nullable=False,
    )
    numero = db.Column(db.String(5), nullable=False, default="")
    militar_id = db.Column(
        db.Integer,
        db.ForeignKey("content.militar.id"),
        nullable=False,
    )
    fecha_de_estado = db.Column(db.Date, nullable=False)
    estado = db.Column(
        Enum(
            EstadoLibreta,
            native_enum=False,
            values_callable=lambda enum_cls: [estado.value for estado in enum_cls],
        ),
        default=EstadoLibreta.REGISTRADO,
        nullable=False
    )
    grupo = db.Column(db.String(5), nullable=False)

    tipo_libreta = db.relationship("TipoLibreta", backref="libretas")
    solicitante = db.relationship("Solicitante", back_populates="libreta")
    militar = db.relationship("Militar", back_populates="libretas")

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

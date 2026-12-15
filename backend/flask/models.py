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

    id = db.Column(db.BigInteger, primary_key=True)
    nombre = db.Column(db.String(3), nullable=False)

    solicitantes = db.relationship("Solicitante", back_populates="grupo")


class Solicitante(db.Model):
    __tablename__ = "solicitante"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.BigInteger, primary_key=True)
    grupo_sanguineo = db.Column(db.String(5), nullable=False)
    estatura = db.Column(db.String(10), nullable=False)
    edad = db.Column(db.Integer, nullable=False)
    peso = db.Column(db.Float, nullable=False)
    grupo_id = db.Column(
        db.BigInteger,
        db.ForeignKey("content.grupo.id"),
        nullable=False,
    )

    grupo = db.relationship("Grupo", back_populates="solicitantes")
    libreta = db.relationship("Libreta", back_populates="solicitante", uselist=False)
    persona = db.relationship("Persona", back_populates="solicitante", uselist=False)

class Rango(db.Model):
    __tablename__ = "rango"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.BigInteger, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)

    militares = db.relationship("Militar", back_populates="rango")


class Militar(db.Model):
    __tablename__ = "militar"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.BigInteger, primary_key=True)
    rango_id = db.Column(
        db.BigInteger,
        db.ForeignKey("content.rango.id"),
        nullable=False,
    )

    libretas = db.relationship("Libreta", back_populates="militar")
    persona = db.relationship("Persona", back_populates="militar", uselist=False)
    rango = db.relationship("Rango", back_populates="militares")


class Persona(db.Model):
    __tablename__ = "persona"
    __table_args__ = (
        db.CheckConstraint(
            "solicitante_id IS NOT NULL OR militar_id IS NOT NULL",
            name="persona_asociada_a_solicitante_o_militar",
        ),
        {"schema": "content"},
    )

    id = db.Column(db.BigInteger, primary_key=True)
    primer_nombre = db.Column(db.String(50), nullable=False)
    segundo_nombre = db.Column(db.String(50), nullable=False, default="")
    apellido_paterno = db.Column(db.String(50), nullable=False)
    apellido_materno = db.Column(db.String(50), nullable=False)
    solicitante_id = db.Column(
        db.BigInteger,
        db.ForeignKey("content.solicitante.id"),
        nullable=True,
        unique=True,
    )
    militar_id = db.Column(
        db.BigInteger,
        db.ForeignKey("content.militar.id"),
        nullable=True,
        unique=True,
    )

    solicitante = db.relationship("Solicitante", back_populates="persona")
    militar = db.relationship("Militar", back_populates="persona")

class TipoLibreta(db.Model):
    __tablename__ = "tipo_libreta"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.BigInteger, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

class Libreta(db.Model):
    __tablename__ = "libreta"
    __table_args__ = {"schema": "content"}

    id = db.Column(db.BigInteger, primary_key=True)
    solicitante_id = db.Column(
        db.BigInteger,
        db.ForeignKey("content.solicitante.id"),
        nullable=False,
        unique=True,
    )
    tipo_libreta_id = db.Column(
        db.BigInteger,
        db.ForeignKey("content.tipo_libreta.id"),
        nullable=False,
    )
    numero = db.Column(db.String(5), nullable=False, default="")
    militar_id = db.Column(
        db.BigInteger,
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
    militar_id = db.Column(db.BigInteger)

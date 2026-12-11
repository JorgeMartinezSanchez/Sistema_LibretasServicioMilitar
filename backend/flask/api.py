from flask import Blueprint, jsonify, request
from datetime import date
from decimal import Decimal
from sqlalchemy.exc import SQLAlchemyError

from .auth import require_auth
from .extensions import db
from .models import Restaurante, Plato, Pedido, ItemPedido

bp = Blueprint("api", __name__, url_prefix="/api")


from flask import Blueprint
from routes import libreta_bp

bp = Blueprint("api", __name__, url_prefix="/api")
bp.register_blueprint(libreta_bp)
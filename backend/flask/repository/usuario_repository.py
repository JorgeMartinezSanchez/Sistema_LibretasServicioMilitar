from ..models import UsuarioDjango
from .repository import Repository


class UsuarioRepository(Repository):
    model = UsuarioDjango
    default_order = (UsuarioDjango.id,)
from ..models import Solicitante
from .repository import Repository


class SolicitanteRepository(Repository):
    model = Solicitante
    default_order = (Solicitante.id,)
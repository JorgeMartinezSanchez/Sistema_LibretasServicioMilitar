import logging

from .services import Services
logger = logging.getLogger(__name__)
from ..repository import UsuarioRepository
from ..dtos.usuario_dtos import UsuarioDTO

class UsuarioService:
    def __init__(self, usuario_repo: UsuarioRepository):
        self.repo = usuario_repo

    def get_usuario(self, userId) -> list[UsuarioDTO]:
        try:
            return self.repo.getOne(userId)
        except Exception:
            self.repo.rollback()
            logger.exception("Error al obtener el usuario")
            raise
        finally:
            self.repo.close()
from ..models import UsuarioDjango

class UsuarioRepository:
    model = UsuarioDjango
    default_order = (UsuarioDjango.id,)

    def getOne(self, entity_id):
        """Devuelve la entidad o None si no existe."""
        return self.session.get(self.model, entity_id)

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

    def close(self):
        self.session.close()

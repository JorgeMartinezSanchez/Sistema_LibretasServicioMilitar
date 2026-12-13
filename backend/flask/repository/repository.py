from sqlalchemy import func, select


class Repository:
    """Superclase con las operaciones comunes a todos los repositorios.

    Cada subclase solo indica su modelo (y opcionalmente su orden por
    defecto) y agrega las consultas propias de su entidad.
    """

    model = None
    default_order = () 

    def __init__(self, session):
        if self.model is None:
            raise TypeError(f"{type(self).__name__} debe definir 'model'.")
        self.session = session

    # --- lectura ---------------------------------------------------------

    def getAll(self):
        return self._listar()

    def _listar(self, *condiciones):
        """Ayudante para las subclases: getAll con condiciones WHERE opcionales."""
        query = select(self.model).where(*condiciones).order_by(*self.default_order)
        return self.session.scalars(query).all()

    def getOne(self, entity_id):
        """Devuelve la entidad o None si no existe."""
        return self.session.get(self.model, entity_id)

    def count(self):
        return self.session.scalar(select(func.count()).select_from(self.model))

    # --- escritura (no confirma: eso lo decide el servicio) --------------

    def create(self, entity):
        self.session.add(entity)
        self.session.flush()  # envía el INSERT sin confirmar: asigna entity.id
        return entity

    def update(self, entity, **changes):
        for field, value in changes.items():
            if not hasattr(entity, field):
                raise AttributeError(f"{type(entity).__name__} no tiene el atributo '{field}'.")
            setattr(entity, field, value)

        self.session.flush()
        return entity
    
    def delete(self, entity):
        self.session.delete(entity)
        self.session.flush()

    def refresh(self, entity):
        """Recarga la entidad y sus relaciones desde la base (dentro de la transacción)."""
        self.session.refresh(entity)
        return entity

    # --- transacción -----------------------------------------------------

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

    def close(self):
        self.session.close()

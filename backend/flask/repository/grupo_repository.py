from sqlalchemy import func, select

from ..models import Grupo, Solicitante
from .repository import Repository

class GrupoRepository(Repository):
    model = Grupo
    default_order = (Grupo.id,)
    CUPO = 20

    def obtener_disponible(self) -> Grupo:
        query = (
            select(Grupo)
            .outerjoin(Solicitante, Solicitante.grupo_id == Grupo.id)
            .group_by(Grupo.id)
            .having(func.count(Solicitante.grupo_id) < self.CUPO)
            .order_by(Grupo.id)
            .limit(1)
        )
        grupo = self.session.scalars(query).first()
        if grupo is None:
            grupo = Grupo(nombre=self._siguiente_nombre())
            self.session.add(grupo)
            self.session.flush()  # genera el id sin hacer commit
        return grupo

    def _siguiente_nombre(self) -> str:
        usados = set(self.session.scalars(select(Grupo.nombre)))
        numeros = [
            int(nombre[2:])
            for nombre in usados
            if nombre and nombre.startswith("G-") and nombre[2:].isdigit()
        ]
        siguiente = max(numeros, default=0) + 1
        while f"G-{siguiente}" in usados:
            siguiente += 1
        return f"G-{siguiente}"
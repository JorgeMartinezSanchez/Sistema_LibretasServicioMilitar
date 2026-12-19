from ...models import EstadoLibreta, Libreta
from .libreta_estado import LibretaState


class LibretaEnviadoParaCorreccion(LibretaState):
    estado = EstadoLibreta.DEVUELTO_PARA_CORRECCION

    def editar(self, cambios: dict) -> Libreta:
        """Aplica los cambios permitidos sobre la libreta devuelta para corrección."""
        tipo_libreta = cambios.get("tipo_libreta")
        if tipo_libreta is not None:
            self.modelo.tipo_libreta = tipo_libreta
            self.tipo_libreta = tipo_libreta
            self.tipo_libreta_id = tipo_libreta.id

        solicitante = self.modelo.solicitante
        persona = solicitante.persona

        for campo in ("primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno"):
            if campo in cambios:
                setattr(persona, campo, cambios[campo])

        for campo in ("grupo_sanguineo", "estatura", "edad", "peso"):
            if campo in cambios:
                setattr(solicitante, campo, cambios[campo])

        return self.modelo

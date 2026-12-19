from ...models import EstadoLibreta, Libreta
from ...errors import StatePatternError
from .libreta_estado import LibretaState
from .libreta_registrado import LibretaRegistrado
from .libreta_enviado import LibretaEnviado
from .libreta_recibido import LibretaRecibido
from .libreta_enviado_para_correccion import LibretaEnviadoParaCorreccion
from .libreta_revisado import LibretaRevisado
from .libreta_entregado import LibretaEntregado
from .libreta_por_revertir import LibretaPorRevertir
from .libreta_revertido import LibretaRevertido

_ESTADOS: dict[EstadoLibreta, type[LibretaState]] = {
    EstadoLibreta.REGISTRADO: LibretaRegistrado,
    EstadoLibreta.ENVIADO: LibretaEnviado,
    EstadoLibreta.RECIBIDO: LibretaRecibido,
    EstadoLibreta.DEVUELTO_PARA_CORRECCION: LibretaEnviadoParaCorreccion,
    EstadoLibreta.REVISADO: LibretaRevisado,
    EstadoLibreta.ENTREGADO: LibretaEntregado,
    EstadoLibreta.POR_REVERTIR: LibretaPorRevertir,
    EstadoLibreta.REVERTIDO: LibretaRevertido,
}


def crear_estado(libreta: Libreta) -> LibretaState:
    """Devuelve la instancia de LibretaState que corresponde al estado actual."""
    try:
        estado = EstadoLibreta(libreta.estado)
    except (TypeError, ValueError) as error:
        raise StatePatternError(f"Estado de libreta inválido: {libreta.estado!r}.") from error

    estado_clase = _ESTADOS.get(estado)
    if estado_clase is None:
        raise StatePatternError(f"No existe un estado para '{estado.value}'.")
    return estado_clase(libreta)


__all__ = [
    "LibretaState",
    "crear_estado",
    "LibretaRegistrado",
    "LibretaEnviado",
    "LibretaRecibido",
    "LibretaEnviadoParaCorreccion",
    "LibretaRevisado",
    "LibretaEntregado",
    "LibretaPorRevertir",
    "LibretaRevertido",
]

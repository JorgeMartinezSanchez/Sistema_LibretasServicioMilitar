import logging
from decimal import Decimal

from ..dtos.libreta_dtos import ItemPedidosDTO_Input, ItemPedidosDTO_Output
from ..errors import BusinessRuleError, NotFoundError
from ..models import ItemPedido, Pedido, Plato
from ..repositories.item_pedido import ItemPedidoRepository
from ..repositories.pedido_repository import PedidoRepository
from ..repositories.plato_repository import PlatoRepository
from ..state.pedidos import estado_de

logger = logging.getLogger(__name__)
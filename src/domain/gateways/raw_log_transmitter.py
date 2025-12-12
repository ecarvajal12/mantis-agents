from src.domain.entities.raw_log_block import RawLogBlock
from abc import ABC, abstractmethod


class RawLogTransmitter(ABC):
    """
    Interfaz para la transmisión de logs crudos entre el agente R (Recolector) y 
    el agente P (Procesador)
    """
    @abstractmethod
    async def transmit_raw_block(self, raw_block: RawLogBlock, behavior_context) -> bool:
        """Envía un bloque de log crudo al Agente Procesador."""
        pass

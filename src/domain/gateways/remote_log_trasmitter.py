from typing import List
from src.domain.entities.log_entry import LogEntry
from abc import ABC, abstractmethod


class RemoteLogTransmitter(ABC):
    """
    Interfaz para la transmisión de logs a través de la red (SPADE).
    """
    @abstractmethod
    async def transmit_logs(self, log_entries: List[LogEntry], behavior_context) -> bool:
        """Envía una lista de LogEntry al Agente Central."""
        pass

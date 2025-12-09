from typing import List
from src.domain.entities.log_entry import LogEntry
from abc import ABC, abstractmethod


class RemoteLogTransmitter(ABC):
    """
    Interfaz para la transmisión de logs a través de la red (SPADE).
    """
    @abstractmethod
    def transmit_logs(self, log_entries: List[LogEntry]) -> bool:
        """Envía una lista de LogEntry al Agente Central."""
        pass

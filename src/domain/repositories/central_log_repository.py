from typing import List
from src.domain.entities.log_entry import LogEntry
from abc import ABC, abstractmethod


class CentralLogRepository(ABC):
    """
    Interfaz para la persistencia en el servidor central (PostgreSQL).
    """

    @abstractmethod
    def persist_logs(self, log_entries: List[LogEntry]) -> int:
        """Guarda un lote de logs estructurados."""
        pass

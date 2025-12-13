from src.domain.entities.log_entry import LogEntry
from typing import List
from abc import ABC, abstractmethod


class LocalLogRepository(ABC):
    """
    Interfaz para la persistencia local de logs (SQLite3).
    """

    @abstractmethod
    def save_processed_log(self, log_entry: LogEntry) -> LogEntry:
        """Persiste un LogEntry estructurado y devuelve la entidad con su id."""
        pass

    def get_unsynced_logs(self, limit: int = 100) -> List[LogEntry]:
        """Recupera los LogEntry que aún no han sido sincronizados."""
        pass

    def mark_as_synced(self, log_ids: List[int]) -> None:
        """Marca los logs especificados por ID como sincronizados."""
        pass

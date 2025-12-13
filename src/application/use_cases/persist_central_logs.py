from typing import List
from src.domain.repositories.central_log_repository import CentralLogRepository
from src.domain.entities.log_entry import LogEntry


class PersistCentralLogs:
    """
    [Agente C - Central]
    Caso de uso para recibir y persistir logs en PostgreSQL.
    """

    def __init__(self, central_repo: CentralLogRepository):
        self._central_repo = central_repo

    def execute(self, log_entries: List[LogEntry]):
        """
        Recibe la lista de LogEntry y los persiste.
        """
        count = self._central_repo.persist_logs(log_entries)
        print(f"[Agente C] Persistidos {count} logs en PostgreSQL.")

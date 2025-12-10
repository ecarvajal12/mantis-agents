import sqlite3
from typing import List
from src.domain.repositories.local_log_repository import LocalLogRepository
from src.domain.entities.log_entry import LogEntry

DATABASE_FILE = "local_monitor.db"

SQL_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hostname TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    level TEXT NOT NULL,
    source_file TEXT NOT NULL,
    message TEXT NOT NULL,
    synced BOOLEAN NOT NULL DEFAULT 0
);
"""


class SQLiteLogRepository(LocalLogRepository):
    """
    Implementa la interfaz ILocalLogRepository usando SQLite3.
    """

    def __init__(self):
        self._conn = sqlite3.connect(DATABASE_FILE)
        self._cursor = self._conn.cursor()
        self._cursor.execute(SQL_CREATE_TABLE)
        self._conn.commit()

    def _row_to_log_entry(self, row: tuple) -> LogEntry:
        """Convierte una fila de DB a una entidad LogEntry."""
        return LogEntry(
            id=row[0],
            hostname=row[1],
            timestamp=row[2],
            level=row[3],
            source_file=row[4],
            message=row[5]
        )

    def save_processed_log(self, log_entry: LogEntry) -> LogEntry:
        """Persiste un LogEntry y actualiza la entidad con su ID."""
        sql = """
        INSERT INTO logs (hostname, timestamp, level, source_file, message) 
        VALUES (?, ?, ?, ?, ?)
        """

        self._cursor.execute(sql, (
            log_entry.hostname,
            log_entry.timestamp,
            log_entry.level,
            log_entry.source_file,
            log_entry.message
        ))

        self._conn.commit()
        log_entry.id = self._cursor.lastrowid
        return log_entry

    def get_unsynced_logs(self, limit: int = 100) -> List[LogEntry]:
        """Recupera logs que no estan sincronizados, es decir cuyo campo synced es igual a 0."""
        sql = """
        SELECT id, hostname, timestamp, level, source_file, message, synced
        FROM logs WHERE synced = O LIMIT ?
        """
        self._cursor.execute(sql, (limit,))
        rows = self._cursor.fetchall()
        return [self._row_to_log_entry(row) for row in rows]

    def mark_as_synced(self, log_ids: List[int]) -> None:
        """Marca logs por ID como sincronizados (synced = 1)."""
        if not log_ids:
            return

        # Uso de un placeholder dinámico seguro para la lista de IDs
        placeholders = ",".join("?" * len(log_ids))
        sql = f"""
        UPDATE logs SET synced = 1 WHERE id IN ({placeholders})
        """
        self._cursor.execute(sql, log_ids)
        self._conn.commit()

    def __del__(self):
        """Cierra la conexión al eliminar el objeto"""
        self._conn.close()

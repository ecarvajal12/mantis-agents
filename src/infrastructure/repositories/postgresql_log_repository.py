import psycopg2
from typing import List
from src.domain.repositories.central_log_repository import CentralLogRepository
from src.domain.entities.log_entry import LogEntry

DB_CONFIG = {
    "host": "localhost",
    "database": "mantis_db",
    "user": "admin",
    "password": "admin",
}

SQL_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS central_logs (
    id SERIAL PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    level VARCHAR(50) NOT NULL,
    source_file VARCHAR(255) NOT NULL,
    message TEXT NOT NULL
);
"""

class PostgreSQLLogRepository(CentralLogRepository):
    """
    Repositorio para la persistencia central de logs en PostgreSQL.
    """

    def __init__(self):
        self._conn = None
        self.connect()

    def connect(self):
        try:
            self._conn = psycopg2.connect(**DB_CONFIG)
            self._cursor = self._conn.cursor()
            self._cursor.execute(SQL_CREATE_TABLE)
            self._conn.commit()
            print("Conexión a PostgreSQL exitosa.")

        except Exception as e:
            print(f"ERROR: No se pudo conectar a PostgreSQL. {e}")
            raise

    def persist_logs(self, log_entries: List[LogEntry]) -> int:
        """
        Persiste un lote de LogEntry en la base de datos central.
        """
        if not log_entries:
            return 0

        insert_sql = """
        INSERT INTO central_logs (hostname, timestamp, level, source_file, message)
        VALUES (%s, %s, %s, %s, %s)uneg
        """

        values = [
            (
                entry.hostmame,
                entry.timestamp,
                entry.level,
                entry.source_file,
                entry.message,
            )
            for entry in log_entries
        ]

        try:
          self._cursor.executemany(insert_sql, values)
          self._conn.commit()
          return len(values)
        
        except Exception as e:
            self._conn.rollback()
            print(f"Error al insertar logs en PostgreSQL: {e}")
            return 0

    def __del__(self):
        if self._conn:
            self._conn.close

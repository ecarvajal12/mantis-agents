from typing import Optional
from src.domain.repositories.local_log_repository import LocalLogRepository
from src.domain.entities.raw_log_block import RawLogBlock
from src.domain.entities.log_entry import LogEntry


class ProcessAndPersistLogs():
    """
    [Agente P - Procesador]
    Caso de uso para recibir un RawLogBlock, parsearlo y guardarlo en SQLite.
    """

    def __init__(self, local_repo: LocalLogRepository):
        self._local_repo = local_repo

    def _parse_line_to_entry(self, hostname: str, file_path: str, line: str) -> Optional[LogEntry]:
        """
        Lógica compleja para convertir una línea de texto a LogEntry.
        """
        try:
            # Ejemplo simplificado: [Timestamp] [Level] Message
            parts = line.split()
            if len(parts) < 3:
                return None

            # Extracción de los campos
            timestamp = parts[0]
            level = parts[1].upper()
            message = " ".join(parts[2:])

            # Filtrar solo logs críticos (ej. ERROR, CRITICAL)
            if level in ['ERROR', 'CRITICAL', 'ALERT', 'EMERG']:
                return LogEntry(
                    hostname=hostname,
                    timestamp=timestamp,
                    level=level,
                    source_file=file_path,
                    message=message
                )

            return None

        except Exception as e:
            # Manejar errores de parsing
            return None

    def execute(self, raw_block: RawLogBlock):
        """
        Procesa el RawLogBlock y persiste las entidades LogEntry en la DB local.
        """
        saved_count = 0
        for line in raw_block.raw_content:
            log_entry = self._parse_line_to_entry(
                hostname=raw_block.hostname,
                file_path=raw_block.file_path,
                line=line
            )

            if log_entry:
                # Persistir (Delegando la persistencia al Repositorio SQLite)
                self._local_repo.save_processed_log(log_entry)
                saved_count += 1

        print(f"[{raw_block.hostname}] Procesados y guardados {saved_count} logs críticos.")

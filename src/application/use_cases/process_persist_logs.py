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
        Lógica de parsing ajustada al formato: 
        [TIMESTAMP] [PROGRAMA/IDENTIFICADOR] [NIVEL]: [MENSAJE]
        """
        try:
            # 1. Definir los niveles Syslog críticos y sus equivalentes en texto:
            CRITICAL_LEVELS = [
                'EMERG',    # Emergency
                'ALERT',    # Alert
                'CRIT',     # Critical (El nivel real que usa logger -p daemon.crit)
                'ERR',      # Error (El nivel que usamos: logger -p daemon.err)
                'WARNING',  # Warning
                'ERROR',    # Equivalente en aplicaciones
                'CRITICAL'  # Equivalente en aplicaciones
            ]
            
            # 2. Dividir la línea por espacios (el delimitador principal)
            parts = line.split()
            
            # Verificación mínima (Timestamp, Programa, Nivel: )
            if len(parts) < 3:
                return None 

            # 3. Extracción de los campos
            timestamp = parts[0]
            # parts[1] es el PROGRAMA/IDENTIFICADOR (lo descartamos o usamos como source_file secundario)
            
            # El nivel está en parts[2], pero incluye un ':' al final (ej. 'ERR:')
            raw_level = parts[2]
            level = raw_level.strip(':').upper()
            
            # El mensaje comienza a partir de parts[3]
            message = " ".join(parts[3:])

            # 4. Filtrar logs críticos
            if level in CRITICAL_LEVELS:
                # 5. Si es crítico, persistir
                return LogEntry(
                    hostname=hostname,
                    timestamp=timestamp,
                    level=level,
                    source_file=file_path,
                    message=message
                )

            return None

        except Exception as e:
            # Si quieres depurar, puedes imprimir el error aquí.
            # print(f"Error de parsing en línea: '{line}' - {e}")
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

from typing import Optional


class LogEntry:
    """
    Representa un registro de log estructurado y procesado.
    Es la entidad principal de negocio que se persiste y sincroniza.
    """

    def __init__(
        self,
        hostname: str,
        timestamp: str,
        level: str,
        source_file: str,
        message: str,
        id: Optional[int] = None
    ):
        self.hostname = hostname
        self.timestamp = timestamp
        self.level = level
        self.source_file = source_file
        self.message = message
        self.id = id

    def to_dict(self):
        return {
            "hostname": self.hostname,
            "timestamp": self.timestamp,
            "level": self.level,
            "source_file": self.source_file,
            "message": self.message,
            "id": self.id
        }

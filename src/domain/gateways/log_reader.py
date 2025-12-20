from typing import List, Any
from abc import ABC, abstractmethod


class LogReader(ABC):
    """
    Interfaz para la lectura de archivos de log.
    La posición (last_position) puede ser un offset de byte (archivos) o un cursor (Journald).
    """

    @abstractmethod
    def read_critical_logs(self, file_path: str, last_position: Any) -> tuple[List[str], Any]:
        """
        Lee nuevas líneas desde la última posición conocida y retorna
        las líneas de log y la nueva posición (offset o cursor).
        """
        pass

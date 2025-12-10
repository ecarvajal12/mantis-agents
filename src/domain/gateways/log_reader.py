from typing import List
from abc import ABC, abstractmethod


class LogReader(ABC):
    """
    Interfaz para la lectura de archivos de log en el sistema operativo del host.
    """
    @abstractmethod
    def read_critical_logs(self, file_path: str, last_position: int) -> tuple[List[str], int]:
        """
        Lee nuevas líneas desde la última posición conocida y retorna
        las líneas de log y la nueva posición final.
        """
        pass

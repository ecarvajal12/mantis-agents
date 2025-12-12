import os
from typing import List
from src.domain.gateways.log_reader import LogReader


class LogFileAdapter(LogReader):
    """
    Implementa la interfaz LogReader.
    Utiliza IO estándar de Python para leer logs desde un punto de inicio (offset).
    """

    def read_critical_logs(self, file_path: str, last_position: int) -> tuple[List[str], int]:
        lines = []
        new_position = last_position

        if not os.path.exists(file_path):
            print(f"Advertencia: Archivo no encontrado en {file_path}")
            return [], last_position

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                # Mover el puntero al inicio de la última posición conocida
                f.seek(last_position)

                # Leer nuevas líneas
                for line in f:
                    lines.append(line.strip())

                # Obtener la posición actual (el final de la lectura)
                new_position = f.tell()

        except IOError as e:
            print(f"Error de IO al leer {file_path}: {e}")
            return [], last_position

        return lines, new_position

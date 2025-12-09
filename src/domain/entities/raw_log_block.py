from typing import List


class RawLogBlock:
    """
    Representa el bloque de texto puro extraído de un archivo de log
    por el Agente Recolector (R).
    """

    def __init__(self, hostname: str, file_path: str, raw_content: List[str]):
        self.hostname = hostname
        self.file_path = file_path
        self.raw_content = raw_content

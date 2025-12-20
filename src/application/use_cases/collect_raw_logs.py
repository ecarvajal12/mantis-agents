from typing import Any
from src.domain.gateways.raw_log_transmitter import RawLogTransmitter
from src.domain.gateways.log_reader import LogReader
from src.domain.entities.raw_log_block import RawLogBlock


class CollectRawLogs:
    """
    [Agente R - Recolector]
    Caso de uso para leer logs del sistema y empaquetarlos como RawLogBlock.
    """

    def __init__(self, log_reader: LogReader, raw_transmitter: RawLogTransmitter):
        self._log_reader = log_reader
        self._raw_transmitter = raw_transmitter

    async def execute(self, hostname: str, file_path: Any, last_position: int, behavior_context):
        """
        Lee el log, envía el bloque crudo al Agente P y devuelve la nueva posición.
        """
        # 1. Leer logs
        raw_lines, new_position = self._log_reader.read_critical_logs(file_path, last_position)

        if raw_lines:
            # 2. Crear entidad RawLogBlock
            raw_block = RawLogBlock(hostname, file_path, raw_lines)

            # 3. Transmitir
            success = await self._raw_transmitter.transmit_raw_block(raw_block, behavior_context)

            if success:
                print(f"[{hostname}] Transmitidos {len(raw_lines)} líneas de log crudo de {file_path}")
            else:
                # Lógica de reintento o manejo de errores de transmisión
                print(f"[{hostname}] ERROR al transmitir logs crudos.")

        return new_position

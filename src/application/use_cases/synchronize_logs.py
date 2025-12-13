from typing import List
from src.domain.repositories.local_log_repository import LocalLogRepository
from src.domain.gateways.remote_log_trasmitter import RemoteLogTransmitter
from src.domain.entities.log_entry import LogEntry


class SynchronizeLogs:
    """
    [Agente S - Sincronizador]
    Caso de uso para mover logs estructurados de la DB local a la central.
    """

    def __init__(self, local_repo: LocalLogRepository, remote_transmitter: RemoteLogTransmitter):
        self._local_repo = local_repo
        self._remote_transmitter = remote_transmitter

    async def execute(self, behavior_context, batch_size: int = 100):
        """
        Busca logs pendientes, los envía y marca como sincronizados.
        """
        # 1. Recuperar logs no sincronizados
        logs_to_sync: List[LogEntry] = self._local_repo.get_unsynced_logs(batch_size)

        if not logs_to_sync:
            # print("No hay logs pendientes de sincronización.")
            return

        print(f"Iniciando sincronización de {len(logs_to_sync)} logs.")

        # 2. Transmitir
        success = await self._remote_transmitter.transmit_logs(logs_to_sync, behavior_context)

        if success:
            # 3. Marcar como sincronizados si la transmisión fue exitosa
            log_ids = [log.id_local for log in logs_to_sync if log.id_local is not None]
            self._local_repo.mark_as_synced(log_ids)
            print(f"Sincronización exitosa. Marcados {len(log_ids)} logs.")

        else:
            # La próxima ejecución intentará reenviar estos mismos logs
            print("ERROR: Falló la transmisión al servidor central. Reintentando después.")

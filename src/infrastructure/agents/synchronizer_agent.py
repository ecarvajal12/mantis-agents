from src.infrastructure.repositories.sqlite_log_repository import SQLiteLogRepository
from src.infrastructure.adapters.spade_transmitter_adapter import SPADETransmitterAdapter, CENTRAL_AGENT_JID
from src.domain.repositories.local_log_repository import LocalLogRepository
from src.domain.gateways.remote_log_trasmitter import RemoteLogTransmitter
from src.application.use_cases.synchronize_logs import SynchronizeLogs
from spade.behaviour import PeriodicBehaviour
from spade.agent import Agent

SYNCHRONIZER_AGENT_JID = "synchronizer_agent@localhost"


class SynchronizerAgent(Agent):
    """
    Agente S: Lee logs no sincronizados de SQLite y los envía al Agente Central (C).
    """

    def __init__(self, jid, password, batch_size=100, verify_cert=False, debug=False):
        super().__init__(jid, password, verify_cert, debug)
        self.batch_size = batch_size
        self.local_repo: LocalLogRepository = SQLiteLogRepository()
        self.remote_transmitter: RemoteLogTransmitter = SPADETransmitterAdapter(self.jid)
        self.sync_uc = SynchronizeLogs(self.local_repo, self.remote_transmitter)

    async def setup(self):
        print(f"Agente S (Sincronizador) iniciado. JID: {self.jid}")
        # El comportamiento se ejecuta cada 30 segundos
        sync_b = self.SyncBehaviour(period=30)
        self.add_behaviour(sync_b)

    class SyncBehaviour(PeriodicBehaviour):
        async def run(self):
            agent: SynchronizerAgent = self.agent
            await agent.sync_uc.execute(behavior_context=self, batch_size=agent.batch_size)

        async def on_failure(self, exception):
            print(f"ERROR grave en Sincronizador: {exception}")
            await super().on_failure(exception)

import asyncio
from src.infrastructure.adapters.spade_transmitter_adapter import SPADETransmitterAdapter
from src.infrastructure.adapters.multi_os_log_reader import MultiOSLogReader
from src.infrastructure.adapters.log_file_adapter import LogFileAdapter
from src.domain.gateways.raw_log_transmitter import RawLogTransmitter
from src.domain.gateways.log_reader import LogReader
from src.application.use_cases.collect_raw_logs import CollectRawLogs
from spade.behaviour import PeriodicBehaviour
from spade.agent import Agent

# Diccionario de archivos a monitorizar y su respectiva posición de lectura
LOG_FILES = {
    "/var/log/syslog": None,
    "/var/log/auth.log": None,
}


class CollectorAgent(Agent):
    """
    Agente R: Lee logs del sistema de archivos y los transmite crudos al Agente P.
    """

    def __init__(self, jid, password, hostname, verify_cert=False, debug=False):
        super().__init__(jid, password, verify_cert, debug)
        self.hostname = hostname
        self.log_positions = LOG_FILES.copy()
        # self.log_reader: LogReader = LogFileAdapter()
        self.log_reader: LogReader = MultiOSLogReader()
        self.raw_transmitter: RawLogTransmitter = SPADETransmitterAdapter(jid)
        self.collect_uc = CollectRawLogs(self.log_reader, self.raw_transmitter)

    async def setup(self):
        print(f"Agente R ({self.hostname}) iniciado. JID: {self.jid}")

        # Registrar el comportamiento periódico
        collect_b = self.CollectLogBehaviour(period=5)  # Ejecutar cada 5 segundos
        self.add_behaviour(collect_b)

    class CollectLogBehaviour(PeriodicBehaviour):
        async def run(self):
            agent: CollectorAgent = self.agent
            print(f"[{agent.hostname}] Ejecutando recolección de logs...")

            for file_path, last_pos in agent.log_positions.items():
                # Ejecutar el Caso de Uso
                new_pos = await agent.collect_uc.execute(agent.hostname, file_path, last_pos, behavior_context=self)

                # Actualizar el offset de lectura para la próxima ejecución
                agent.log_positions[file_path] = new_pos

                await asyncio.sleep(0.5)  # Pequeña pausa para no saturar

            print(f"[{agent.hostname}] Recolección finalizada.")

import json
from src.infrastructure.repositories.sqlite_log_repository import SQLiteLogRepository
from src.domain.repositories.local_log_repository import LocalLogRepository
from src.domain.entities.raw_log_block import RawLogBlock
from src.application.use_cases.process_persist_logs import ProcessAndPersistLogs
from spade.template import Template
from spade.behaviour import CyclicBehaviour
from spade.agent import Agent


class ProcessorAgent(Agent):
    """
    Agente P: Recibe logs crudos del Agente R, los procesa a LogEntry,
    y los persiste en la base de datos local (SQLite).
    """

    def __init__(self, jid, password, verify_cert=False, debug=False):
        super().__init__(jid, password, verify_cert, debug)
        self.local_repo: LocalLogRepository = SQLiteLogRepository()
        self.process_uc = ProcessAndPersistLogs(self.local_repo)

    async def setup(self):
        print(f"Agente P iniciado. JID: {self.jid}")

        # Definición del Template de Mensajes
        # Solo escuchar mensajes de logs crudos
        template = Template(metadata={"performative": "inform", "ontology": "raw_logs"})

        # Registrar el comportamiento de recepción
        receive_b = self.ReceiveRawLogBehaviour()
        self.add_behaviour(receive_b, template)

    class ReceiveRawLogBehaviour(CyclicBehaviour):
        async def run(self):
            agent: ProcessorAgent = self.agent

            # Esperar mensaje (no bloqueante)
            msg = await self.receive(timeout=10)

            if msg:
                print(f"[Agente P] Recibido RawLogBlock del agente {msg.sender}.")
                try:
                    # Deserializar el contenido JSON
                    data = json.loads(msg.body)

                    # Crear Entidad RawLogBlock
                    raw_block = RawLogBlock(
                        hostname=data['hostname'],
                        file_path=data['file_path'],
                        raw_content=data['raw_content']
                    )

                    # Ejecutar el Caso de Uso
                    agent.process_uc.execute(raw_block)

                except json.JSONDecodeError:
                    print(f"Error: Mensaje recibido con formato JSON inválido.")
                except Exception as e:
                    print(f"Error en el procesamiento del log: {e}")
            else:
                # print("[Agente P] Esperando mensajes...")
                pass  # No hacer nada si no hay mensajes.

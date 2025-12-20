import json
from src.infrastructure.repositories.postgresql_log_repository import PostgreSQLLogRepository
from src.domain.repositories.central_log_repository import CentralLogRepository
from src.domain.entities.log_entry import LogEntry
from src.application.use_cases.persist_central_logs import PersistCentralLogs
from spade.template import Template
from spade.behaviour import CyclicBehaviour
from spade.agent import Agent
from datetime import datetime


class CentralAgent(Agent):
    """
    Agente C: Recibe LogEntries del Agente S y los guarda en PostgreSQL.
    """

    def __init__(self, jid, password, verify_cert=False, debug=False):
        super().__init__(jid, password, verify_cert, debug)
        self.central_repo: CentralLogRepository = PostgreSQLLogRepository()
        self.persist_uc = PersistCentralLogs(self.central_repo)

    async def setup(self):
        print(f"Agente C (Central) iniciado. JID: {self.jid}")
        template = Template(metadata={"performative": "inform", "ontology": "structured_logs"})
        receive_b = self.ReceiveLogBehaviour()
        self.add_behaviour(receive_b, template)

    class ReceiveLogBehaviour(CyclicBehaviour):
        async def run(self):
            agent: CentralAgent = self.agent

            # Esperar mensaje
            msg = await self.receive(timeout=10)

            if msg:
                print(f"[Agente C] Recibido lote de logs del agente {msg.sender}.")
                try:
                    # Deserializar el contenido JSON (lista de diccionarios)
                    data_list = json.loads(msg.body)

                    # Convertir diccionarios a entidades LogEntry
                    log_entries = []

                    for d in data_list:
                        ts_seconds = float(d["timestamp"]) / 1000000.0
                        dt_object = datetime.fromtimestamp(ts_seconds)

                        log_entries.append(
                            LogEntry(
                                hostname=d["hostname"],
                                timestamp=dt_object,
                                level=d["level"],
                                source_file=d["source_file"],
                                message=d["message"],
                            )
                        )

                    # Ejecutar el Caso de Uso (Persistencia)
                    agent.persist_uc.execute(log_entries)

                except json.JSONDecodeError:
                    print(f"Error: Mensaje recibido con formato JSON inválido.")
                except Exception as e:
                    print(f"Error en la persistencia central: {e}")
            else:
                # print("[Agente C] Esperando mensajes...")
                pass

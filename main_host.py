import socket
import os
import asyncio
from src.infrastructure.agents.synchronizer_agent import SynchronizerAgent, SYNCHRONIZER_AGENT_JID
from src.infrastructure.agents.processor_agent import ProcessorAgent
from src.infrastructure.agents.collector_agent import CollectorAgent
from src.infrastructure.adapters.spade_transmitter_adapter import PROCESSOR_AGENT_JID

# --- CONFIGURACIÓN ---
XMPP_SERVER_DOMAIN = "localhost"
PASSWORD = "password_segura"
HOST_HOSTNAME = socket.gethostname()
COLLECTOR_JID = f"collector_{HOST_HOSTNAME}@{XMPP_SERVER_DOMAIN}"
PROCESSOR_JID = PROCESSOR_AGENT_JID
SYNCHRONIZER_JID = SYNCHRONIZER_AGENT_JID


async def main():
    print(f"--- Iniciando Agentes de Monitorización en Host: {HOST_HOSTNAME} ---")

    # Agente Procesador (P): Escucha y Persiste en SQLite
    agent_p = ProcessorAgent(jid=PROCESSOR_JID, password="processor_password")
    await agent_p.start()

    # Agente Recolector (R): Lee Logs y Envía a P
    agent_r = CollectorAgent(jid=COLLECTOR_JID, password="collector_password", hostname=HOST_HOSTNAME)
    await agent_r.start()

    # Agente Sincronizador (S): Lee SQLite y Envía a C
    agent_s = SynchronizerAgent(jid=SYNCHRONIZER_JID, password="synchronizer_password")
    await agent_s.start()

    print("Todos los agentes del host (R, P, S) están corriendo.")

    # Mantener el script corriendo para que los agentes permanezcan activos
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    if not os.environ.get("SPADE_LOG_LEVEL"):
        os.environ["SPADE_LOG_LEVEL"] = "WARNING"

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSistema de Agentes del Host detenido.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

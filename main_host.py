import socket
import os
import asyncio
from src.infrastructure.agents.processor_agent import ProcessorAgent
from src.infrastructure.agents.collector_agent import CollectorAgent
from src.infrastructure.adapters.spade_transmitter_adapter import PROCESSOR_AGENT_JID

# --- CONFIGURACIÓN ---
XMPP_SERVER_DOMAIN = "localhost"
HOST_HOSTNAME = socket.gethostname()
COLLECTOR_JID = f"collector_{HOST_HOSTNAME}@{XMPP_SERVER_DOMAIN}"
PROCESSOR_JID = PROCESSOR_AGENT_JID
PASSWORD = "password_segura"


async def main():
    agent_p = ProcessorAgent(jid=PROCESSOR_JID, password=PASSWORD)
    await agent_p.start()

    agent_r = CollectorAgent(jid=COLLECTOR_JID, password=PASSWORD, hostname=HOST_HOSTNAME)
    await agent_r.start()

    print(f"Agentes R y P desplegados en el host {HOST_HOSTNAME}.")

    # Mantener el script corriendo para que los agentes permanezcan activos
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    if not os.environ.get("SPADE_LOG_LEVEL"):
        os.environ["SPADE_LOG_LEVEL"] = "WARNING"

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Sistema de Agentes detenido por el usuario.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

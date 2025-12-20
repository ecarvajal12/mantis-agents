import os
import asyncio
from src.infrastructure.agents.central_agent import CentralAgent
from src.infrastructure.adapters.spade_transmitter_adapter import CENTRAL_AGENT_JID

# --- CONFIGURACIÓN DEL ENTORNO XMPP ---
XMPP_SERVER_DOMAIN = "localhost"
PASSWORD = "central_password"

CENTRAL_JID = CENTRAL_AGENT_JID
# ---


async def main():
    print("--- Iniciando Agente Central de Persistencia (PostgreSQL) ---")

    # 1. Agente Central (C): Recibe logs y Persiste en PostgreSQL
    agent_c = CentralAgent(jid=CENTRAL_JID, password=PASSWORD)
    await agent_c.start()

    print("Agente Central (C) está corriendo y escuchando por logs.")

    # Mantener el script corriendo
    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    if not os.environ.get("SPADE_LOG_LEVEL"):
        os.environ["SPADE_LOG_LEVEL"] = "WARNING"

    try:
        # Asegúrate de que tu base de datos PostgreSQL esté corriendo antes de ejecutar esto
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nAgente Central detenido.")

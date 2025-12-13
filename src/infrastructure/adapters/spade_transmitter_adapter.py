import json
from typing import List
from src.domain.gateways.remote_log_trasmitter import RemoteLogTransmitter
from src.domain.gateways.raw_log_transmitter import RawLogTransmitter
from src.domain.entities.raw_log_block import RawLogBlock
from src.domain.entities.log_entry import LogEntry
from spade.message import Message

PROCESSOR_AGENT_JID = "processor_agent@localhost"
CENTRAL_AGENT_JID = "central_agent@localhost"


class SPADETransmitterAdapter(RawLogTransmitter, RemoteLogTransmitter):
    """
    Implementa las interfaces de transmisión usando el framework SPADE.
    """

    def __init__(self, sender_jid):
        # Almacenamos JID destino
        self.sender_jid = sender_jid

    async def transmit_raw_block(self, raw_block: RawLogBlock, behavior_context) -> bool:
        """
        [Implementación de RawLogTransmitter] Envia RawLogBlock de agente R (Recolector)
        a agente P (Procesador).
        """
        try:
            # 1. Serializar el RawLogBlock a JSON
            content_dict = {
                "hostname": raw_block.hostname,
                "file_path": raw_block.file_path,
                "raw_content": raw_block.raw_content
            }

            content_json = json.dumps(content_dict)

            # 2. Construir el mensaje SPADE
            msg = Message(
                to=PROCESSOR_AGENT_JID,
                body=content_json,
                # Usar INFORM para notificar al Agente P sobre nuevos logs crudos
                metadata={"performative": "inform", "ontology": "raw_logs"}
            )

            # 3. Enviar el mensaje
            await behavior_context.send(msg)
            return True

        except Exception as e:
            print(f"Error al enviar RawLogBlock a P: {e}")
            return False

    async def transmit_logs(self, log_entries: List[LogEntry], behavior_context) -> bool:
        """
        [Implementación de RemoteLogTransmitter] Envía LogEntry de agente S (Sincronizador) 
        a agente C (Central).
        """
        try:
            # 1. Serializar la lista de LogEntry a JSON
            content_list = [entry.to_dict() for entry in log_entries]
            content_json = json.dumps(content_list)

            # 2. Construir el mensaje
            msg = Message(
                to=CENTRAL_AGENT_JID,
                body=content_json,
                # Usar INFORM para notificar al Agente Central sobre los datos a persistir
                metadata={"performative": "inform", "ontology": "structured_logs"}
            )

            # 3. Enviar el mensaje
            await behavior_context.send(msg)
            return True

        except Exception as e:
            print(f"Error al enviar LogEntries a C: {e}")
            return False

import subprocess
import os
import json
from typing import List, Any
from src.domain.gateways.log_reader import LogReader


# --- CONFIGURACIÓN ---
# Ruta típica de persistencia del Systemd Journal
JOURNAL_PATH = "/var/log/journal"


class MultiOSLogReader(LogReader):
    """
    Implementa LogReader. Adapta la lectura a sistemas basados en Rsyslog (archivos planos)
    o Systemd Journal (binario, usando journalctl).
    """

    def __init__(self):
        # Detección: Si no existe /var/log/syslog pero existe /var/log/journal,
        # asumimos que la fuente primaria es el Journal.
        self.is_journal_centric = os.path.isdir(JOURNAL_PATH) and not os.path.exists("/var/log/syslog")
        print(f"Lector de Logs: {'JournalD' if self.is_journal_centric else 'Archivos Planos'} detectado.")

    def _read_from_file(self, file_path: str, last_position: int) -> tuple[List[str], int]:
        """Lógica para leer logs de archivos planos (Debian 11)."""
        lines = []
        new_position = last_position if isinstance(last_position, int) else 0

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                f.seek(new_position)

                for line in f:
                    lines.append(line.strip())

                new_position = f.tell()

        except IOError as e:
            print(f"Error de IO al leer {file_path}: {e}")
            return [], new_position

        return lines, new_position
    
    def _read_from_journal(self, file_path: str, last_position: str) -> tuple[List[str], str]:
        """
        Lógica para leer logs del Systemd Journal (Debian 12+).
        'last_position' es el último CURSOR conocido.
        """
        lines = []
        # Cursor inicial (desde el inicio) si no hay un cursor previo
        start_cursor = last_position if last_position and isinstance(last_position, str) else ""
        new_cursor = start_cursor

        # Mapeo de archivos de log a filtros de journalctl
        filter_args = [] # Usamos una lista para manejar múltiples argumentos de filtro

        if "syslog" in file_path or "daemon" in file_path:
            # Filtra logs generales de nivel INFO o superior (argumento separado)
            filter_args.append("-p")
            filter_args.append("info..emerg")
        elif "auth.log" in file_path:
            # Filtra por el campo _COMM (ej. sshd)
            filter_args.append("_COMM=sshd") 
        elif "kern.log" in file_path:
            # Filtra solo mensajes del kernel
            filter_args.append("-k")

        # Si tienes otros logs que monitorizar, agrega su lógica aquí.
        # Si un archivo de log no mapea a un filtro (ej. /var/log/my_app.log), 
        # filter_args estará vacío, lo cual ahora manejaremos.

        cmd = [
            "journalctl",
            "-o", "json",
            "--no-pager",
            "-q", # Modo silencioso
        ]

        # 2. Agregar argumentos condicionalmente:

        # 2a. Agregar los filtros mapeados (si existen)
        if filter_args and filter_args != ["-k"]: 
            # Evitamos agregar el "-k" directamente si no queremos forzar el kernel log
            # Simplemente extendemos la lista de comandos con los filtros
            cmd.extend(filter_args)
        
        # 2b. Manejo especial para -k
        if "-k" in filter_args:
            cmd.append("-k")


        # 2c. Agregar el cursor (si existe)
        if start_cursor:
            print("AVISO: Saltando la lectura por cursor debido a inestabilidad del formato.")
            #cmd.extend(["--after-cursor", start_cursor])
        
        # 2d. Límite de logs
        cmd.extend(["-n", "500"]) 

        # DEBUG: Imprimir el comando final para verificarlo
        # print(f"Comando journalctl: {' '.join(cmd)}")

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            for line in result.stdout.splitlines():
                if not line.strip(): continue
                try:
                    entry = json.loads(line)
                    
                    # 1. Obtener el cursor para la próxima lectura
                    current_cursor = entry.get("__CURSOR", new_cursor) 
                    new_cursor = current_cursor # Actualizamos el cursor con cada entrada
                    
                    # 2. Formatear la entrada para la capa P
                    timestamp = entry.get("__REALTIME_TIMESTAMP", "")
                    level_num = entry.get("PRIORITY", 6) # 6=INFO
                    message = entry.get("MESSAGE", "")
                    
                    level_text = {0: "EMERG", 1: "ALERT", 2: "CRIT", 3: "ERR", 4: "WARNING", 5: "NOTICE", 6: "INFO", 7: "DEBUG"}.get(int(level_num), "UNKNOWN")

                    lines.append(f"{timestamp} {entry.get('SYSLOG_IDENTIFIER', 'JOURNAL')} {level_text}: {message}")
                    
                except json.JSONDecodeError:
                    continue 

        except subprocess.CalledProcessError as e:
            print(f"Error al ejecutar journalctl: {e.stderr}")
            return [], last_position 
        
        except FileNotFoundError:
            print("ERROR: El comando 'journalctl' no fue encontrado.")
            return [], last_position
        
        # Si no se leyó nada, new_cursor será igual a start_cursor.
        return lines, new_cursor

    def read_critical_logs(self, file_path: str, last_position: Any) -> tuple[List[str], Any]:
          """Método principal que decide la estrategia de lectura."""
          if self.is_journal_centric:
              # Para Journal, la posición inicial es una cadena de cursor vacía
              initial_pos = ""
              return self._read_from_journal(file_path, last_position if last_position else initial_pos)
          else:
              # Para archivos planos, la posición inicial es 0
              initial_pos = 0
              return self._read_from_file(file_path, last_position if last_position else initial_pos)
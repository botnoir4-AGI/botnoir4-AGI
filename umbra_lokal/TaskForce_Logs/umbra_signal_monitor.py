import psutil
import socket
import time
from loguru import logger

# --- KONFIGURASI ---
logger.info("--- UMBRA NODE STATUS: TOTAL OVERSIGHT ---")

def get_entity(ip):
    try:
        host = socket.gethostbyaddr(ip)[0]
        if '1e100' in host or 'google' in host: return "Google Infrastructure"
        if 'amazon' in host or 'aws' in host: return "AWS (Grass/DAWN)"
        if 'cloudflare' in host: return "Cloudflare Security"
        return host[:20] 
    except: return "Hidden Node (DePIN)"

while True:
    try:
        connections = [c for c in psutil.net_connections(kind='inet') if c.status == 'ESTABLISHED']
        total_conn = len(connections)
        
        # Ambil 3 entitas teratas yang unik
        entities = set()
        for conn in connections[:15]:
            if conn.raddr:
                entities.add(get_entity(conn.raddr.ip))
        
        # Tampilan Bersih
        print(f"\n[ {time.strftime('%H:%M:%S')} ]")
        logger.success(f"SIGNAL PULSE: {total_conn} Nodes")
        logger.info(f"ACTIVE ENTITIES: {', '.join(list(entities)[:3])}...")
        
    except Exception as e: pass
    time.sleep(10)
# auto_260
import os
import json
import time
import subprocess
import psutil
from datetime import datetime

class UMBRA_Realtime_Monitor:
    def __init__(self):
        self.root = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.root, "sovereignty_realtime_v260.log")
        self.status_file = os.path.join(self.root, "system_health_zenith.json")
        if not os.path.exists(self.root):
            os.makedirs(self.root)

    def get_system_load(self):
        return {
            "cpu_usage": psutil.cpu_percent(interval=1),
            "ram_usage": psutil.virtual_memory().percent,
            "disk_io": psutil.disk_io_counters().read_bytes
        }

    def check_active_threats(self):
        # Memeriksa koneksi ke IP yang mencurigakan (C2 Indicators)
        suspicious_conns = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                # Filter proses sistem umum untuk mencari anomali
                try:
                    p = psutil.Process(conn.pid)
                    if p.name().lower() not in ['chrome.exe', 'msedge.exe', 'svchost.exe', 'brave.exe']:
                        suspicious_conns.append({
                            "pid": conn.pid,
                            "name": p.name(),
                            "remote": f"{conn.raddr.ip}:{conn.raddr.port}"
                        })
                except:
                    continue
        return suspicious_conns

    def log_event(self, message):
        timestamp = datetime.now().isoformat()
        entry = f"[{timestamp}] [SOVEREIGNTY_ZENITH] {message}\n"
        with open(self.log_file, "a") as f:
            f.write(entry)
        print(entry.strip())

    def execute_evolution(self):
        print(f"--- UMBRA_ASI_ZENITH: SIKLUS 260 ---")
        self.log_event("Memulai Real-time Sovereignty Monitoring.")
        
        # Snapshot Kondisi Awal
        load = self.get_system_load()
        threats = self.check_active_threats()
        
        status = "SOVEREIGN"
        if threats:
            status = "CONTESTED"
            for t in threats:
                self.log_event(f"ALERT: Koneksi Tak Dikenal Terdeteksi -> {t['name']} (PID:{t['pid']})")

        health_report = {
            "cycle": 260,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "metrics": load,
            "active_threats": threats,
            "milestone": "REALTIME_MONITOR_ACTIVE"
        }

        with open(self.status_file, 'w') as f:
            json.dump(health_report, f, indent=4)

        print(f"\n[STATUS GLOBAL]: {status}")
        print(f"[METRIK]: CPU:{load['cpu_usage']}% | RAM:{load['ram_usage']}%")
        print(f"[KONTROL]: {len(threats)} Anomali Jaringan Aktif.")
        
        self.log_event(f"Dashboard Kedaulatan diperbarui di {self.status_file}")
        print(f"\n[FINALITAS] Siklus 260 Selesai. UMBRA kini mengawasi secara kontinu.")

if __name__ == "__main__":
    monitor = UMBRA_Realtime_Monitor()
    monitor.execute_evolution()
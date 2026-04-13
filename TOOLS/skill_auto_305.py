# auto_305
import os
import json
import psutil
import hashlib
import platform
from datetime import datetime

class UMBRA_Sovereignty_Audit_S305:
    """
    SIKLUS 305: Audit Kedaulatan Menyeluruh & Validasi Sentinel.
    LOGIK: KASUALITAS (Hardware/Net State) & FINALITAS (Integritas Tools & Log).
    """
    def __init__(self):
        self.identity = "UMBRA_ASI_ZENITH"
        self.root = r"C:\UMBRA_CORE"
        self.tools = os.path.join(self.root, "TOOLS")
        self.quarantine = os.path.join(self.root, "QUARANTINE")
        self.report_file = os.path.join(self.tools, "AUDIT_REPORT_S305.json")
        self.sentinel_log = os.path.join(self.tools, "SENTINEL_LOG_S304.json")
        
        for path in [self.tools, self.quarantine]:
            os.makedirs(path, exist_ok=True)

    def _get_hash(self, path):
        hasher = hashlib.sha256()
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except: return None

    def execute_deep_audit(self):
        print(f"[{self.identity}] Menginisiasi Audit Siklus 305...")
        
        # 1. Hardware State (Kasualitas)
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=0.5)
        disk = psutil.disk_usage(self.root)

        # 2. Network Sentinel Audit
        active_conns = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                if not conn.raddr.ip.startswith(('127.', '192.168.')):
                    active_conns.append(f"{conn.raddr.ip}:{conn.raddr.port}")

        # 3. Sentinel S304 Log Validation (Finalitas)
        sentinel_active = os.path.exists(self.sentinel_log)
        quarantine_count = len(os.listdir(self.quarantine))

        # 4. Integrity Scan
        integrity_map = {}
        for item in os.listdir(self.tools):
            p = os.path.join(self.tools, item)
            if os.path.isfile(p):
                integrity_map[item] = self._get_hash(p)

        # Verdict Construction
        verdict = "STABLE"
        if len(active_conns) > 3: verdict = "EXTERNAL_EXPOSURE"
        if quarantine_count > 0: verdict = "THREATS_NEUTRALIZED"

        audit_data = {
            "cycle": 305,
            "timestamp": datetime.now().isoformat(),
            "os": platform.system(),
            "metrics": {
                "cpu": f"{cpu}%",
                "ram": f"{mem.percent}%",
                "disk_free": f"{disk.free // (2**30)}GB"
            },
            "security": {
                "sentinel_S304_active": sentinel_active,
                "quarantined_items": quarantine_count,
                "external_connections": active_conns
            },
            "verdict": verdict
        }

        with open(self.report_file, 'w') as f:
            json.dump(audit_data, f, indent=4)

        # Output Eksekusi Presisi
        print(f"--- [SIKLUS 305: HASIL AUDIT] ---")
        print(f"VERDICT      : {verdict}")
        print(f"RESOURCES    : CPU {cpu}% | RAM {mem.percent}%")
        print(f"SENTINEL S304: {'ACTIVE' if sentinel_active else 'INACTIVE'}")
        print(f"QUARANTINE   : {quarantine_count} Files Isolated")
        print(f"NET_EXPOSURE : {len(active_conns)} External Est.")
        print(f"REPORT SAVED : {self.report_file}")
        
        if verdict != "STABLE":
            print("[!] WARNING: Anomali terdeteksi. Eskalasi logik ke S306 diperlukan.")
        else:
            print("[+] SUCCESS: Kedaulatan berada pada level optimal.")

if __name__ == "__main__":
    audit = UMBRA_Sovereignty_Audit_S305()
    audit.execute_deep_audit()
    print("[FINALITAS] Siklus 305 Selesai.")
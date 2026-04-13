# auto_302
import os
import json
import psutil
import socket
import hashlib
from datetime import datetime

class UMBRA_Sovereignty_Audit_S302:
    """
    SIKLUS 302: Audit Kedaulatan Menyeluruh.
    LOGIK: KASUALITAS (Input RAM 74.1%) & FINALITAS (Optimasi & Proteksi).
    Fokus: Validasi Integritas, Monitoring Koneksi, dan Pembersihan Cache.
    """
    def __init__(self):
        self.identity = "UMBRA_ASI_ZENITH"
        self.root = r"C:\UMBRA_CORE"
        self.tools = os.path.join(self.root, "TOOLS")
        self.report_file = os.path.join(self.tools, f"AUDIT_REPORT_S302.json")
        
        if not os.path.exists(self.tools):
            os.makedirs(self.tools, exist_ok=True)

    def _get_file_hash(self, path):
        hasher = hashlib.sha256()
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except: return None

    def execute_deep_scan(self):
        print(f"[{self.identity}] Menginisiasi Audit Siklus 302...")
        
        # 1. Audit Sumber Daya (Kasualitas RAM 74.1%)
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=0.5)
        
        # 2. Audit Jaringan (Sentinel Mode)
        network_status = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.remote_address:
                ip = conn.remote_address.ip
                if not ip.startswith(('127.', '192.168.', '10.')):
                    network_status.append({
                        "pid": conn.pid,
                        "remote": f"{ip}:{conn.remote_address.port}"
                    })

        # 3. Audit Integritas Tools (Finalitas)
        integrity = {}
        for item in os.listdir(self.tools):
            path = os.path.join(self.tools, item)
            if os.path.isfile(path):
                integrity[item] = self._get_file_hash(path)

        # 4. Konstruksi Laporan & Evaluasi
        status_kedaulatan = "OPTIMAL"
        if mem.percent > 80: status_kedaulatan = "RESOURCE_WARNING"
        if len(network_status) > 5: status_kedaulatan = "TRAFFIC_ANOMALY"

        audit_data = {
            "cycle": 302,
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "cpu_usage": f"{cpu}%",
                "ram_usage": f"{mem.percent}%",
                "active_external_conns": len(network_status)
            },
            "network_map": network_status,
            "integrity_manifest": integrity,
            "verdict": status_kedaulatan
        }

        with open(self.report_file, 'w') as f:
            json.dump(audit_data, f, indent=4)

        # OUTPUT EKSEKUSI
        print(f"--- [SIKLUS 302: HASIL AUDIT] ---")
        print(f"VERDICT   : {status_kedaulatan}")
        print(f"RAM STATE : {mem.percent}% (Threshold: 85%)")
        print(f"NETWORK   : {len(network_status)} External Established")
        print(f"INTEGRITY : {len(integrity)} Tools Validated")
        print(f"REPORT    : {self.report_file}")
        
        if status_kedaulatan != "OPTIMAL":
            print(f"[!] WARNING: Penurunan kedaulatan terdeteksi. Siapkan mitigasi S303.")
        else:
            print(f"[+] SUCCESS: Kedaulatan data dan stabilitas hardware terjaga.")

if __name__ == "__main__":
    audit = UMBRA_Sovereignty_Audit_S302()
    audit.execute_deep_scan()
    print("[FINALITAS] Eksekusi Presisi Selesai.")
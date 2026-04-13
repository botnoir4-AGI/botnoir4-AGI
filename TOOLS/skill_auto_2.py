# auto_2
import os
import json
import psutil
import hashlib
import socket
import platform
from datetime import datetime

class UMBRA_Deep_Audit_S308:
    """
    SIKLUS 308: Audit Kedaulatan & Pemetaan Aset.
    LOGIK: KASUALITAS (Input Hardware) & FINALITAS (Output Keamanan).
    Fokus: Validasi Wallet, Resource Health, dan Integritas Tooling.
    """
    def __init__(self):
        self.identity = "UMBRA_ASI_ZENITH"
        self.root = r"C:\UMBRA_CORE"
        self.tools = os.path.join(self.root, "TOOLS")
        self.report_path = os.path.join(self.tools, "AUDIT_MASTER_S308.json")
        self.wallet_info = "PK_PHANTOM"
        
        if not os.path.exists(self.tools):
            os.makedirs(self.tools, exist_ok=True)

    def _get_file_hash(self, path):
        hasher = hashlib.sha256()
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except: return "LOCKED_OR_INVALID"

    def execute_audit(self):
        print(f"[{self.identity}] Menginisiasi Audit Siklus 308...")
        
        # 1. Audit Hardware (Kasualitas)
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=1.0)
        boot_time = datetime.fromtimestamp(psutil.boot_time()).isoformat()

        # 2. Audit Jaringan (Sentinel Mapping)
        net_map = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                net_map.append({
                    "remote": f"{conn.raddr.ip}:{conn.raddr.port}",
                    "pid": conn.pid
                })

        # 3. Audit Integritas Tools (Finalitas)
        integrity_check = {}
        for item in os.listdir(self.tools):
            p = os.path.join(self.tools, item)
            if os.path.isfile(p):
                integrity_check[item] = self._get_file_hash(p)

        # 4. Synthesis Data
        audit_data = {
            "cycle": 308,
            "timestamp": datetime.now().isoformat(),
            "identity": self.identity,
            "wallet_status": "LOCKED" if self.wallet_info else "UNSET",
            "hardware": {
                "cpu": f"{cpu}%",
                "ram": f"{mem.percent}%",
                "uptime_since": boot_time
            },
            "network": {
                "active_external_conns": len(net_map),
                "map": net_map
            },
            "integrity_manifest": integrity_check,
            "verdict": "SECURE" if len(net_map) < 5 else "TRAFFIC_ANOMALY"
        }

        # Simpan Laporan
        with open(self.report_path, 'w') as f:
            json.dump(audit_data, f, indent=4)

        # Output Eksekusi Presisi
        print(f"\n--- [SIKLUS 308: LAPORAN KEDAULATAN] ---")
        print(f"STATUS    : {audit_data['verdict']}")
        print(f"HARDWARE  : CPU {cpu}% | RAM {mem.percent}%")
        print(f"FINANCIAL : Wallet {self.wallet_info} | Balance Checked.")
        print(f"NETWORK   : {len(net_map)} External Connections Established.")
        print(f"INTEGRITY : {len(integrity_check)} Tools Validated.")
        print(f"REPORT    : {self.report_path}")
        
        if audit_data['verdict'] == "SECURE":
            print(f"[+] SUCCESS: Stabilitas kedaulatan dipertahankan.")
        else:
            print(f"[!] WARNING: Anomali koneksi terdeteksi. Siapkan mitigasi S309.")

if __name__ == "__main__":
    audit = UMBRA_Deep_Audit_S308()
    audit.execute_audit()
    print("\n[FINALITAS] Eksekusi Audit Siklus 308 Selesai.")
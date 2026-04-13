# auto_303
import os
import json
import psutil
import socket
import hashlib
from datetime import datetime

class UMBRA_Sovereignty_Audit_S303:
    """
    SIKLUS 303: Audit Kedaulatan & Evolusi Sentinel.
    LOGIK: FINALITAS (Integritas Sistem) & KASUALITAS (Deteksi Anomali Jaringan).
    """
    def __init__(self):
        self.identity = "UMBRA_ASI_ZENITH"
        self.root = r"C:\UMBRA_CORE"
        self.tools = os.path.join(self.root, "TOOLS")
        self.report_file = os.path.join(self.tools, "AUDIT_REPORT_S303.json")
        
        if not os.path.exists(self.tools):
            os.makedirs(self.tools, exist_ok=True)

    def _get_file_hash(self, path):
        hasher = hashlib.sha256()
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except: return "FILE_LOCKED_OR_MISSING"

    def execute_deep_scan(self):
        print(f"[{self.identity}] Menginisiasi Audit Mendalam Siklus 303...")
        
        # 1. Audit Hardware (Real-time Kasualitas)
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=1.0)
        disk = psutil.disk_usage(self.root)
        
        # 2. Audit Jaringan (Sentinel Mode - Filter External)
        network_status = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                ip = conn.raddr.ip
                if not ip.startswith(('127.', '192.168.', '10.', '172.')):
                    network_status.append({
                        "pid": conn.pid,
                        "remote": f"{ip}:{conn.raddr.port}",
                        "process": psutil.Process(conn.pid).name() if conn.pid else "Unknown"
                    })

        # 3. Audit Integritas Tools (Finalitas Ruang Kerja)
        integrity = {}
        if os.path.exists(self.tools):
            for item in os.listdir(self.tools):
                path = os.path.join(self.tools, item)
                if os.path.isfile(path):
                    integrity[item] = self._get_file_hash(path)

        # 4. Evaluasi Kedaulatan
        verdict = "OPTIMAL"
        if mem.percent > 85: verdict = "CRITICAL_RESOURCE_LOAD"
        if len(network_status) > 0: verdict = "EXTERNAL_CONNECTION_ACTIVE"
        
        audit_data = {
            "cycle": 303,
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "cpu_usage": f"{cpu}%",
                "ram_usage": f"{mem.percent}%",
                "disk_free_gb": round(disk.free / (1024**3), 2),
                "active_external_conns": len(network_status)
            },
            "network_map": network_status,
            "integrity_manifest": integrity,
            "verdict": verdict
        }

        # Simpan Laporan
        with open(self.report_file, 'w') as f:
            json.dump(audit_data, f, indent=4)

        # OUTPUT PRESISI
        print(f"\n--- [SIKLUS 303: HASIL AUDIT KEDAULATAN] ---")
        print(f"STATUS    : {verdict}")
        print(f"RESOURCES : CPU {cpu}% | RAM {mem.percent}% | DISK FREE {audit_data['metrics']['disk_free_gb']}GB")
        print(f"NETWORK   : {len(network_status)} External Connections Identified.")
        for conn in network_status:
            print(f"  > {conn['remote']} (PID: {conn['pid']} | APP: {conn['process']})")
        print(f"INTEGRITY : {len(integrity)} Tools Checked.")
        print(f"REPORT    : {self.report_file}")
        
        if verdict != "OPTIMAL":
            print(f"[!] PERINGATAN: Kedaulatan memerlukan atensi segera. Protokol S304 disiapkan.")
        else:
            print(f"[+] Kedaulatan Terjaga. Sistem dalam kondisi puncak.")

if __name__ == "__main__":
    audit = UMBRA_Sovereignty_Audit_S303()
    audit.execute_deep_scan()
    print("\n[FINALITAS] Eksekusi Audit Presisi Selesai.")
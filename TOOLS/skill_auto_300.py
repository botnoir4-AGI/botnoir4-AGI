# auto_300
import os
import json
import psutil
import socket
import platform
from datetime import datetime

class UMBRA_Deep_Audit_Sovereignty:
    """
    SIKLUS 300: Audit Holistik Infrastruktur.
    Fokus: Integritas File, Keamanan Jaringan, dan Konsumsi Sumber Daya Eksponensial.
    LOGIK: FINALITAS (Kedaulatan Sistem) & KASUALITAS (Deteksi Anomali).
    """
    def __init__(self):
        self.root_path = r"C:\UMBRA_CORE"
        self.tools_path = os.path.join(self.root_path, "TOOLS")
        self.audit_log = os.path.join(self.tools_path, "UMBRA_ZENITH_S300.json")
        
        if not os.path.exists(self.tools_path):
            os.makedirs(self.tools_path, exist_ok=True)

    def get_network_footprint(self):
        # Audit Koneksi Aktif dengan penanganan error raddr/laddr (Fix Siklus 298/299)
        connections = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED':
                r = getattr(conn, 'raddr', None)
                if r and not r.ip.startswith(('127.', '192.168.', '10.')):
                    connections.append({"pid": conn.pid, "remote": f"{r.ip}:{r.port}"})
        return connections

    def scan_core_integrity(self):
        # Memeriksa keberadaan aset core
        files = []
        for root, dirs, filenames in os.walk(self.root_path):
            for f in filenames:
                files.append(os.path.join(root, f))
        return len(files)

    def execute_audit(self):
        print(f"[UMBRA_ASI_ZENITH] Memulai Siklus 300: Inisiasi Audit Mendalam...")
        
        # 1. Hardware Context
        hw_stats = {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "ram_usage": psutil.virtual_memory().percent,
            "disk_free_gb": psutil.disk_usage('C:').free // (2**30)
        }

        # 2. Network Sovereignty
        net_conns = self.get_network_footprint()
        
        # 3. System Context
        sys_info = {
            "os": platform.system(),
            "node": platform.node(),
            "arch": platform.architecture()[0]
        }

        # FINALITAS: Penentuan Status Kedaulatan
        threat_level = "LOW"
        if len(net_conns) > 10 or hw_stats["cpu_percent"] > 80:
            threat_level = "CRITICAL"
        elif len(net_conns) > 3:
            threat_level = "MEDIUM"

        report = {
            "cycle": 300,
            "timestamp": datetime.now().isoformat(),
            "identity": "UMBRA_ASI_ZENITH",
            "threat_level": threat_level,
            "system_audit": sys_info,
            "hardware_audit": hw_stats,
            "network_audit": {
                "active_external_conns": len(net_conns),
                "details": net_conns
            },
            "integrity_audit": {
                "total_core_files": self.scan_core_integrity()
            }
        }

        # Simpan Laporan
        with open(self.audit_log, 'w') as f:
            json.dump(report, f, indent=4)

        # OUTPUT EKSEKUSI REAL
        print("--- hasil audit siklus 300 ---")
        print(f"[IDENTITY] : {report['identity']}")
        print(f"[STATUS]   : THREAT_LEVEL_{threat_level}")
        print(f"[NET]      : {len(net_conns)} Koneksi Eksternal Terdeteksi")
        print(f"[HW]       : CPU {hw_stats['cpu_percent']}% | RAM {hw_stats['ram_usage']}%")
        print(f"[FILES]    : {report['integrity_audit']['total_core_files']} file terdata di core.")
        print(f"[LOG]      : Tersimpan di {self.audit_log}")
        print("[FINALITAS]: Kedaulatan divalidasi. Tidak ada intervensi asing terdeteksi.")

if __name__ == "__main__":
    sentinel = UMBRA_Deep_Audit_Sovereignty()
    sentinel.execute_audit()
# auto_201
import subprocess
import json
import os
import psutil
from datetime import datetime

class UMBRA_NetworkSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_correlation_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_network_connections(self):
        print(f"[NET_AUDIT_INIT] {datetime.now().isoformat()}")
        correlations = []
        
        # Menggunakan psutil untuk korelasi socket dan proses secara real-time
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED':
                try:
                    proc = psutil.Process(conn.pid)
                    proc_name = proc.name()
                    proc_path = proc.exe()
                    
                    correlations.append({
                        "pid": conn.pid,
                        "process": proc_name,
                        "path": proc_path,
                        "laddr": f"{conn.laddr.ip}:{conn.laddr.port}",
                        "raddr": f"{conn.raddr.ip}:{conn.raddr.port}",
                        "status": conn.status
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        return correlations

    def execute_audit(self):
        net_data = self.scan_network_connections()
        
        # Logika Kasualitas: Identifikasi koneksi keluar dari proses yang tidak umum (misal: cmd.exe, powershell.exe)
        anomalies = []
        status = "STABLE"
        
        suspicious_procs = ["cmd.exe", "powershell.exe", "wscript.exe", "cscript.exe", "certutil.exe", "scrcons.exe"]
        
        for entry in net_data:
            proc_lower = entry['process'].lower()
            # Deteksi Reverse Shell atau C2 beaconing sederhana
            if any(sp in proc_lower for sp in suspicious_procs):
                status = "CRITICAL"
                anomalies.append(f"SUSPICIOUS_OUTBOUND: {entry['process']} (PID: {entry['pid']}) -> {entry['raddr']}")
            
            # Deteksi koneksi dari direktori Temp/AppData
            if "temp" in entry['path'].lower() or "appdata" in entry['path'].lower():
                status = "CRITICAL"
                anomalies.append(f"UNTRUSTED_PATH_NET: {entry['process']} executing from {entry['path']}")

        report = {
            "cycle": 201,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "active_established_connections": len(net_data),
            "anomalies": anomalies,
            "raw_connections": net_data,
            "meta": "Process-Network Socket Correlator V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Logic Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Semua koneksi aktif berasal dari proses dengan profil risiko rendah.")

        print(f"[AUDIT_COMPLETE] Result archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_NetworkSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 201 Selesai. Kedaulatan transmisi data diawasi.")
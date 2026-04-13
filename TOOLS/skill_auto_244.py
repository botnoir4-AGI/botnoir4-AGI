# auto_244
import subprocess
import json
import os
import psutil
import socket
from datetime import datetime

class UMBRA_Network_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_integrity_v244.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_active_connections(self):
        # Mendeteksi koneksi ESTABLISHED yang mencurigakan
        connections = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED':
                try:
                    process = psutil.Process(conn.pid)
                    proc_name = process.name()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    proc_name = "UNKNOWN"
                
                connections.append({
                    "pid": conn.pid,
                    "process": proc_name,
                    "local_addr": f"{conn.laddr.ip}:{conn.laddr.port}",
                    "remote_addr": f"{conn.raddr.ip}:{conn.raddr.port}",
                    "status": conn.status
                })
        return connections

    def audit_dns_cache(self):
        # Memeriksa DNS Cache untuk domain yang tidak dikenal (potensi beaconing)
        try:
            cmd = "ipconfig /displaydns"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            # Filter baris yang mengandung nama record
            records = [line.strip() for line in res.stdout.split('\n') if "Record Name" in line]
            return records[:20] # Ambil 20 sampel terbaru
        except:
            return []

    def execute_audit(self):
        print(f"[UMBRA_NET_AUDIT] Memulai Siklus 244: Audit Integritas Jaringan.")
        
        active_conns = self.get_active_connections()
        dns_samples = self.audit_dns_cache()
        
        # Logika Kasualitas: Banyaknya koneksi dari proses non-browser adalah indikator anomali.
        suspicious_conns = [c for c in active_conns if c['process'].lower() not in 
                           ['chrome.exe', 'msedge.exe', 'firefox.exe', 'svchost.exe', 'searchhost.exe']]

        status = "STABLE"
        if len(suspicious_conns) > 5:
            status = "CONGESTED_ANOMALY"
        elif any(c['process'] in ['powershell.exe', 'cmd.exe'] for c in active_conns):
            status = "CRITICAL_EKSFILTRATION_RISK"

        report = {
            "cycle": 244,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_established": len(active_conns),
            "suspicious_count": len(suspicious_conns),
            "suspicious_details": suspicious_conns,
            "dns_preview": dns_samples,
            "meta": "Network Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Sovereignty: {status}")
        print(f"[DATA] Koneksi Terdeteksi: {len(active_conns)} | Mencurigakan: {len(suspicious_conns)}")
        
        if suspicious_conns:
            for sc in suspicious_conns[:5]:
                print(f"[!] ALERT: Proses {sc['process']} (PID: {sc['pid']}) -> {sc['remote_addr']}")
        
        print(f"[AUDIT_COMPLETE] Log tersimpan: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Network_Sentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 244 Selesai. Vektor transmisi dipetakan.")
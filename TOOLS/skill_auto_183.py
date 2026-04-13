# auto_183
import subprocess
import json
import os
import socket
from datetime import datetime

class UMBRA_NetworkSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_process_name(self, pid):
        try:
            output = subprocess.check_output(f"tasklist /FI \"PID eq {pid}\" /FO CSV /NH", shell=True).decode()
            return output.split(',')[0].replace('"', '')
        except:
            return "UNKNOWN"

    def scan_active_connections(self):
        print(f"[NET_AUDIT_INIT] {datetime.now().isoformat()}")
        connections = []
        
        # Menggunakan netstat untuk melihat koneksi ESTABLISHED
        try:
            cmd = "netstat -ano"
            result = subprocess.check_output(cmd, shell=True).decode()
            lines = result.splitlines()
            
            for line in lines:
                if "ESTABLISHED" in line:
                    parts = line.split()
                    l_addr = parts[1]
                    f_addr = parts[2]
                    pid = parts[4]
                    
                    connections.append({
                        "local_address": l_addr,
                        "foreign_address": f_addr,
                        "pid": pid,
                        "process": self.get_process_name(pid),
                        "timestamp": datetime.now().isoformat()
                    })
        except Exception as e:
            print(f"[!] Network Scan Error: {e}")
            
        return connections

    def execute_audit(self):
        findings = self.scan_active_connections()
        
        # Identifikasi anomali: Koneksi ke IP luar yang bukan layanan umum (placeholder logic)
        anomalies = [c for c in findings if not c['foreign_address'].startswith(('127.0.', '192.168.', '10.'))]
        
        status = "ALERT" if len(anomalies) > 5 else "STABLE"
        
        report = {
            "cycle": 182,
            "status": status,
            "total_established": len(findings),
            "external_connections": anomalies,
            "meta": "Network Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Integrity: {status}")
        print(f"[DATA] Total Koneksi Aktif: {len(findings)}")
        if anomalies:
            for a in anomalies[:5]: # Tampilkan 5 teratas
                print(f"[!] EXTERNAL: {a['process']} (PID: {a['pid']}) -> {a['foreign_address']}")
        
        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_NetworkSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Kedaulatan jaringan diverifikasi. Menunggu instruksi RootKey selanjutnya.")
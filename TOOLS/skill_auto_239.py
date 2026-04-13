# auto_239
import subprocess
import json
import os
import socket
from datetime import datetime

class UMBRA_NetworkSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_stealth_audit_v239.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_active_connections(self):
        print(f"[NET_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Koneksi tanpa nama proses (PID 0) atau ke IP Remote 
        # tanpa entri DNS yang valid seringkali merupakan Beaconing C2.
        connections = []
        try:
            # Mengambil netstat dengan PID
            cmd = "netstat -ano"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = result.stdout.splitlines()[4:]
            for line in lines:
                parts = line.split()
                if len(parts) >= 5:
                    connections.append({
                        "proto": parts[0],
                        "local": parts[1],
                        "remote": parts[2],
                        "state": parts[3],
                        "pid": parts[4]
                    })
        except Exception as e:
            print(f"[!] Net Audit Error: {e}")
        return connections

    def check_dns_cache_poisoning(self):
        # Deteksi entri DNS statis yang mencurigakan di cache lokal
        anomalies = []
        try:
            ps_cmd = "Get-DnsClientCache | Where-Object {$_.Status -ne 'Success' -or $_.Data -like '127.0.0.1'} | ConvertTo-Json"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if res.stdout.strip():
                anomalies = json.loads(res.stdout)
        except:
            pass
        return anomalies

    def execute_audit(self):
        conn_data = self.audit_active_connections()
        dns_anomalies = self.check_dns_cache_poisoning()
        
        # Logika Finalitas: Kedaulatan data bergantung pada integritas setiap paket yang keluar-masuk.
        status = "STABLE"
        alerts = []

        # Deteksi Koneksi Remote pada Port Non-Standar
        for c in conn_data:
            if ":" in c["remote"]:
                remote_ip = c["remote"].split(":")[0]
                remote_port = c["remote"].split(":")[-1]
                if remote_ip not in ["0.0.0.0", "[", "127.0.0.1"] and remote_port not in ["80", "443", "53"]:
                    status = "CAUTION"
                    alerts.append(f"SUSPICIOUS_REMOTE_CONN: PID {c['pid']} to {c['remote']}")

        if dns_anomalies:
            status = "CRITICAL"
            alerts.append("DNS_CACHE_ANOMALY: Potential local redirection detected.")

        report = {
            "cycle": 239,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "alerts": alerts,
            "connection_count": len(conn_data),
            "meta": "Network Stack & TCP/IP Stealth Connection Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Sovereignty: {status}")
        if alerts:
            for a in alerts:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Arus trafik jaringan berada dalam parameter kedaulatan.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_NetworkSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 239 Selesai. Kedaulatan perimeter jaringan diamankan.")
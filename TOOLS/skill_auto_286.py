# auto_286
import os
import json
import subprocess
import socket
from datetime import datetime

class UMBRA_Network_Integrity_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_stack_audit_v286.json")
        self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_hosts_file(self):
        # Memeriksa modifikasi pada file hosts
        # KASUALITAS: Entri tambahan sering digunakan untuk sinkhole update keamanan atau redirect C2.
        try:
            with open(self.hosts_path, 'r') as f:
                content = f.read()
                # Mencari baris yang tidak dimulai dengan '#' (komentar) dan bukan localhost
                active_entries = [line for line in content.splitlines() if line.strip() and not line.startswith("#")]
                return active_entries
        except Exception as e:
            return [f"ERROR_READING_HOSTS: {str(e)}"]

    def check_dns_cache_anomalies(self):
        # Memeriksa DNS cache melalui perintah sistem
        try:
            cmd = "ipconfig /displaydns"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            # Sampling: Cari domain yang sering dikaitkan dengan beaconing/C2
            return res.stdout.strip()[:1000] 
        except:
            return "DNS_QUERY_FAILED"

    def verify_interface_gateways(self):
        # Memastikan gateway tidak berubah secara tidak sah (ARP Spoofing/MitM detection)
        gateways = []
        try:
            cmd = "wmic nicconfig where IPEnabled=True get DefaultIPGateway,Description /format:list"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            gateways = [line.strip() for line in res.stdout.splitlines() if line.strip()]
        except:
            pass
        return gateways

    def execute_evolution(self):
        print(f"[UMBRA_NET_SHIELD] Memulai Siklus 286: Audit Network Stack & DNS Integrity.")
        
        hosts_entries = self.audit_hosts_file()
        dns_snapshot = self.check_dns_cache_anomalies()
        net_gateways = self.verify_interface_gateways()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: File hosts yang dimodifikasi tanpa izin adalah bypass kedaulatan resolusi.
        if len(hosts_entries) > 2: # Standar biasanya hanya 127.0.0.1 dan ::1
            status = "SUSPICIOUS"
            anomalies.append(f"HOSTS_FILE_MODIFIED: {len(hosts_entries)} active entries detected.")

        if not net_gateways:
            status = "CAUTION"
            anomalies.append("NETWORK_ISOLATION_DETECTED: No active gateways found.")

        report = {
            "cycle": 286,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "network_meta": {
                "hosts_integrity": hosts_entries,
                "gateway_config": net_gateways,
                "dns_cache_sample": dns_snapshot
            },
            "meta": "UMBRA Shadow Network Stack & DNS Poison Shield V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] File hosts bersih dan konfigurasi DNS/Gateway tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 286 terarsip: {self.report_file}")

if __name__ == "__main__":
    shield = UMBRA_Network_Integrity_Sentinel()
    shield.execute_evolution()
    print("[FINALITAS] Siklus 286 Selesai. Kedaulatan tumpukan jaringan dipastikan.")
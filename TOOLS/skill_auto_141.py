# auto_141
import subprocess
import json
import os
import re
from datetime import datetime

class NetworkExfilAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "network_exfil_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_dns_cache(self):
        print(f"[NETWORK_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil DNS Cache sistem
            result = subprocess.run(["powershell", "-Command", "Get-DnsClientCache | Select-Object Name, Data, Type | ConvertTo-Json"], capture_output=True, text=True)
            if result.stdout:
                return json.loads(result.stdout)
            return []
        except Exception as e:
            print(f"[!] Error accessing DNS Cache: {e}")
            return []

    def analyze_entropy(self, domain):
        # Sederhana: hitung rasio karakter unik untuk deteksi domain acak (DGA)
        if not domain: return 0
        chars = set(domain)
        return len(chars) / len(domain)

    def execute_audit(self):
        dns_data = self.get_dns_cache()
        if isinstance(dns_data, dict): dns_data = [dns_data]
        
        anomalies = []
        for entry in dns_data:
            name = entry.get("Name", "")
            # Heuristik: Domain sangat panjang (>50) atau memiliki entropi tinggi
            if len(name) > 50 or (len(name) > 20 and self.analyze_entropy(name) > 0.7):
                anomalies.append({
                    "domain": name,
                    "type": entry.get("Type"),
                    "issue": "HIGH_ENTROPY_DOMAIN_POTENTIAL_TUNNEL"
                })

        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "total_records_scanned": len(dns_data)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Communication Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Jalur Komunikasi Mencurigakan: {a['domain']}")
        else:
            print("[SAFE] Tidak ditemukan pola DNS Tunneling atau Beaconing.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = NetworkExfilAuditor()
    sentinel.execute_audit()
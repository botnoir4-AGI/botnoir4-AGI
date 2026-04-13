# auto_103
import subprocess
import json
import os
import re
from datetime import datetime

class DNSTunnelingAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "dns_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_dns_cache(self):
        print(f"[DNS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil cache DNS Windows
            cmd = "ipconfig /displaydns"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_DNS_ACCESS: {str(e)}"

    def calculate_entropy(self, domain):
        # Sederhana: hitung rasio karakter unik untuk deteksi DGA/Tunneling
        if not domain: return 0
        unique_chars = len(set(domain))
        return unique_chars / len(domain) if len(domain) > 0 else 0

    def analyze_dns_entries(self, raw_data):
        anomalies = []
        # Mencari nama record dalam output ipconfig
        matches = re.findall(r"Record Name\s+\.\s+\.\s+\.\s+:\s+([^\s]+)", raw_data)
        
        for domain in matches:
            # Abaikan domain pendek atau standar
            if len(domain) > 15:
                entropy = self.calculate_entropy(domain)
                # Heuristik: Panjang > 20 dan entropi tinggi biasanya indikasi payload terenkripsi dalam subdomain
                if len(domain) > 30 or entropy > 0.7:
                    anomalies.append({
                        "domain": domain,
                        "length": len(domain),
                        "entropy_score": round(entropy, 2),
                        "risk": "POTENTIAL_DNS_TUNNELING_OR_DGA"
                    })
        return anomalies

    def execute_audit(self):
        dns_raw = self.get_dns_cache()
        threats = self.analyze_dns_entries(dns_raw)
        
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_anomalies": threats,
            "summary": f"Scanned {dns_raw.count('Record Name')} DNS cache entries."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network DNS Integrity: {status}")
        if threats:
            for t in threats[:5]:
                print(f"[!] ALERT: High-Entropy Domain: {t['domain']} (Entropy: {t['entropy_score']})")
        else:
            print("[SAFE] Tidak ditemukan pola DNS Tunneling atau DGA pada cache.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = DNSTunnelingAuditor()
    auditor.execute_audit()
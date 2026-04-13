# auto_157
import subprocess
import json
import os
import math
from datetime import datetime

class DNSTunnelAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "dns_audit_results.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def calculate_entropy(self, text):
        if not text: return 0
        probs = [float(text.count(c)) / len(text) for c in set(text)]
        return -sum(p * math.log(p, 2) for p in probs)

    def scan_dns_cache(self):
        print(f"[DNS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            # Mengambil cache DNS melalui PowerShell
            cmd = "powershell -Command \"Get-DnsClientCache | Select-Object Name, Data | ConvertTo-Json\""
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.stdout.strip():
                cache_entries = json.loads(result.stdout)
                if isinstance(cache_entries, dict): cache_entries = [cache_entries]
                
                for entry in cache_entries:
                    domain = entry.get("Name", "")
                    entropy = self.calculate_entropy(domain)
                    
                    # Heuristik: Panjang domain > 50 atau Entropi > 4.0
                    if len(domain) > 64 or entropy > 4.2:
                        findings.append({
                            "domain": domain,
                            "entropy": round(entropy, 2),
                            "length": len(domain),
                            "risk": "SUSPICIOUS_DNS_TUNNELING_PATTERN"
                        })
        except Exception as e:
            print(f"[!] Error: {e}")
        return findings

    def execute_audit(self):
        anomalies = self.scan_dns_cache()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "DNS Entropy & Exfiltration Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Stealth Layer: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: High Entropy Domain Detected: {a['domain']} (Entropy: {a['entropy']})")
        else:
            print("[SAFE] Tidak ditemukan pola DNS Tunneling pada cache.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = DNSTunnelAuditor()
    sentinel.execute_audit()
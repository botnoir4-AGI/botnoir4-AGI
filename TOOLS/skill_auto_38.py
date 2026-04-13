# auto_38
import subprocess
import json
import os
import re
from datetime import datetime

class DNSIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "dns_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_dns_cache(self):
        print(f"[DNS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil DNS cache melalui ipconfig
            cmd = "ipconfig /displaydns"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def parse_dns_data(self, raw_data):
        entries = []
        # Regex untuk menangkap nama record dan IP address yang terkait
        record_blocks = re.split(r'-{3,}', raw_data)
        
        suspicious_patterns = [".top", ".xyz", ".gdn", ".click", ".onion", "temp"]
        
        for block in record_blocks:
            name_match = re.search(r"Record Name\s+\.\s+:\s+([^\s]+)", block)
            ip_match = re.search(r"(?:A \(Host\) Record|AAAA Record)\s+\.\s+:\s+([^\s]+)", block)
            
            if name_match:
                domain = name_match.group(1).lower()
                ip = ip_match.group(1) if ip_match else "N/A"
                
                # Heuristik: Domain TLD mencurigakan atau nama acak (DGA)
                is_suspicious = any(pattern in domain for pattern in suspicious_patterns) or len(domain.split('.')[0]) > 25
                
                if is_suspicious:
                    entries.append({
                        "domain": domain,
                        "ip": ip,
                        "risk": "SUSPICIOUS_TLD_OR_DGA"
                    })
        return entries

    def execute_audit(self):
        raw_data = self.get_dns_cache()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit DNS: {raw_data}")
            return

        threats = self.parse_dns_data(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "suspicious_dns_entries": threats,
            "total_cache_blocks": len(raw_data.split('\n\n'))
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] DNS Cache Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Resolusi mencurigakan terdeteksi: {t['domain']} -> {t['ip']}")
        else:
            print("[SAFE] Tidak ada anomali pada DNS resolver cache.")

        print(f"[AUDIT_COMPLETE] Report disimpan di {self.log_file}")

if __name__ == "__main__":
    sentinel = DNSIntegritySentinel()
    sentinel.execute_audit()
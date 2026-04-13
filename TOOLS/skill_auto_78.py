# auto_78
import subprocess
import json
import os
import re
from datetime import datetime

class KerberosIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kerberos_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_kerberos_tickets(self):
        print(f"[KERBEROS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan klist untuk list tiket yang ada di session saat ini
            cmd = "klist"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_KLIST: {str(e)}"

    def analyze_tickets(self, raw_data):
        anomalies = []
        # Mencari pola masa berlaku tiket yang ekstrem (di atas 10 jam standar atau tahun yang jauh)
        # Golden Ticket seringkali diset untuk expire dalam 10 tahun.
        
        current_year = datetime.now().year
        suspicious_year_pattern = re.compile(rf"(20[3-9][0-9])") # Tahun 2030 ke atas
        
        if "End Time" in raw_data:
            lines = raw_data.splitlines()
            for line in lines:
                if "End Time" in line:
                    match = suspicious_year_pattern.search(line)
                    if match:
                        anomalies.append({
                            "type": "ABNORMAL_TICKET_LIFETIME",
                            "detail": line.strip(),
                            "risk": "POTENTIAL_GOLDEN_TICKET"
                        })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_kerberos_tickets()
        threats = self.analyze_tickets(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "findings": threats,
            "raw_klist": raw_output[:500] if raw_output else "None"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Ticket Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Terdeteksi Anomali Tiket: {t['detail']}")
        else:
            print("[SAFE] Tidak ditemukan tiket Kerberos dengan masa berlaku mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosIntegritySentinel()
    sentinel.execute_audit()
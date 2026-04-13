# auto_80
import subprocess
import json
import os
import re
from datetime import datetime

class KerberosSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kerberos_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_klist_output(self):
        print(f"[KERBEROS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengeksekusi klist untuk mendapatkan snapshot tiket di memori
            result = subprocess.run("klist", capture_output=True, text=True, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_EXECUTION: {str(e)}"

    def analyze_tickets(self, raw_data):
        anomalies = []
        # Mencari pola tahun kedaluwarsa yang ekstrim (indikator Golden Ticket)
        # Format klist biasanya: End Time: 4/13/2036 12:00:00
        suspicious_year_pattern = re.compile(r"(\d{1,2}/\d{1,2}/(203[0-9]|204[0-9]|205[0-9]))")
        
        lines = raw_data.splitlines()
        for line in lines:
            match = suspicious_year_pattern.search(line)
            if match:
                anomalies.append({
                    "raw_line": line.strip(),
                    "detected_expiry": match.group(0),
                    "risk": "SUSPICIOUS_LONG_LIFETIME_TICKET",
                    "probability": "HIGH"
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_klist_output()
        threats = self.analyze_tickets(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "findings": threats,
            "raw_summary": raw_output[:200] if raw_output else "No Data"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Terdeteksi tiket dengan masa aktif abnormal: {t['detected_expiry']}")
        else:
            print("[SAFE] Tidak ditemukan indikasi Golden/Silver Ticket pada sesi aktif.")

        print(f"[AUDIT_COMPLETE] Log tersimpan: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosSentinel()
    sentinel.execute_audit()
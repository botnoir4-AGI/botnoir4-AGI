# auto_83
import subprocess
import json
import os
import re
from datetime import datetime

class KerberosTicketSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kerberos_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_kerberos_data(self):
        print(f"[KERBEROS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan klist untuk mengekstrak informasi tiket aktif
            result = subprocess.run(['klist'], capture_output=True, text=True, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_KLIST_EXEC: {str(e)}"

    def analyze_lifespan(self, raw_data):
        anomalies = []
        # Mencari pola masa berlaku tiket yang ekstrem (indikator Golden Ticket)
        # Seringkali diset untuk expire dalam 10 tahun (3650 hari)
        suspicious_year_pattern = re.compile(r"(\d{1,2}/\d{1,2}/(203[0-9]|204[0-9]|205[0-9]))")
        
        lines = raw_data.splitlines()
        for line in lines:
            if "End Time" in line:
                match = suspicious_year_pattern.search(line)
                if match:
                    anomalies.append({
                        "line": line.strip(),
                        "detected_expiry": match.group(0),
                        "risk": "SUSPICIOUS_TICKET_LIFETIME",
                        "impact": "Potential Golden Ticket persistence"
                    })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_kerberos_data()
        threats = self.analyze_lifespan(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "detected_threats": threats,
            "raw_summary": raw_output[:500] if raw_output else "No tickets found"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Subsystem Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali Tiket Terdeteksi: {t['detected_expiry']}")
        else:
            print("[SAFE] Tidak ditemukan indikasi pemalsuan tiket Kerberos pada sesi aktif.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosTicketSentinel()
    sentinel.execute_audit()
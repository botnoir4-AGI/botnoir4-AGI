# auto_73
import subprocess
import json
import os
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
            # Menggunakan klist untuk melihat tiket yang tersimpan di sesi saat ini
            cmd = "klist"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_tickets(self, raw_data):
        anomalies = []
        if "Cached Tickets" not in raw_data:
            return anomalies

        # Heuristik: Mencari tiket dengan masa berlaku yang tidak wajar (10 tahun+) 
        # yang sering menjadi indikator Golden Ticket.
        lines = raw_data.splitlines()
        for line in lines:
            if "End Time" in line:
                # Contoh format: End Time: 4/13/2036 12:00:00
                year_match = [int(s) for s in line.split() if s.isdigit() and len(s) == 4]
                if year_match and year_match[0] > (datetime.now().year + 1):
                    anomalies.append({
                        "entry": line.strip(),
                        "risk": "SUSPICIOUS_TICKET_LIFETIME",
                        "context": "Potential Golden Ticket detected due to abnormal expiration date."
                    })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_kerberos_tickets()
        threats = self.analyze_tickets(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "detected_anomalies": threats,
            "total_output_len": len(raw_output)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Subsystem: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali Tiket Kerberos: {t['entry']}")
        else:
            print("[SAFE] Tidak ditemukan indikasi Golden Ticket pada sesi aktif.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosIntegritySentinel()
    sentinel.execute_audit()
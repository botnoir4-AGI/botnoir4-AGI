# auto_144
import subprocess
import json
import os
import re
from datetime import datetime

class KerberosAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kerberos_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_tickets(self):
        print(f"[KERBEROS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            # Menggunakan klist untuk list tiket yang ada di memory cache
            result = subprocess.run(["klist"], capture_output=True, text=True, shell=True)
            output = result.stdout

            # Parsing sederhana untuk mencari durasi tiket yang abnormal
            # Mencari pola End Time: 12/31/2035 (Indikator forgery umum)
            tickets = re.findall(r"End Time: (.*)", output)
            for t_end in tickets:
                try:
                    end_date = datetime.strptime(t_end.strip().split()[0], "%m/%d/%Y")
                    current_date = datetime.now()
                    diff = (end_date - current_date).days
                    
                    if diff > 1: # Tiket standar biasanya tidak lebih dari 10-24 jam
                        findings.append({
                            "type": "TICKET_EXPIRY_ANOMALY",
                            "expiry": t_end.strip(),
                            "risk": "CRITICAL_GOLDEN_TICKET_INDICATOR"
                        })
                except:
                    continue

            # Cek penggunaan enkripsi RC4 (Type 23) yang rentan
            if "RSADSI RC4-HMAC" in output or "KerbEncryptionType: 23" in output:
                findings.append({
                    "type": "WEAK_ENCRYPTION",
                    "detail": "RC4 detected in Kerberos cache",
                    "risk": "HIGH_POTENTIAL_FOR_BRUTEFORCE"
                })

        except Exception as e:
            print(f"[!] Kerberos Audit Error: {e}")
        
        return findings

    def execute_audit(self):
        anomalies = self.scan_tickets()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Kerberos Ticket Cache Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Auth Subsystem: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a['type']} -> {a.get('expiry') or a.get('detail')}")
        else:
            print("[SAFE] Tidak ditemukan tanda-tanda pemalsuan tiket Kerberos.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosAuditor()
    sentinel.execute_audit()
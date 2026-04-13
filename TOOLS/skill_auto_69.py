# auto_69
import subprocess
import json
import os
import re
from datetime import datetime

class BITSSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "bits_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_bits_jobs(self):
        print(f"[BITS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan bitsadmin untuk list detail pekerjaan
            cmd = "bitsadmin /list /allusers /verbose"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_BITS: {str(e)}"

    def analyze_bits(self, raw_data):
        anomalies = []
        # Pola deteksi: URL IP publik langsung, file di Temp/AppData, atau skrip PowerShell
        pattern_suspicious = re.compile(r"http://\d{1,3}\.|https://\d{1,3}\.|AppData|Temp|powershell|curl|certutil", re.IGNORECASE)
        
        if "GUID:" in raw_data:
            jobs = raw_data.split("GUID:")
            for job in jobs[1:]:
                if pattern_suspicious.search(job):
                    job_lines = job.strip().splitlines()
                    job_id = job_lines[0].strip() if job_lines else "UNKNOWN"
                    anomalies.append({
                        "job_id": job_id,
                        "context": "SUSPICIOUS_TRANSFER_OR_COMMAND",
                        "risk": "HIGH_PERSISTENCE_RISK"
                    })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_bits_jobs()
        threats = self.analyze_bits(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "detected_jobs": threats,
            "mission_logic": "CAUSALITY_FINALITY"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] BITS Subsystem Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: BITS Job mencurigakan ditemukan: {t['job_id']}")
        else:
            print("[SAFE] Tidak ditemukan antrean BITS yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = BITSSentinel()
    sentinel.execute_audit()
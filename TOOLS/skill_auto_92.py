# auto_92
import subprocess
import json
import os
from datetime import datetime

class BITSIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "bits_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_bits_jobs(self):
        print(f"[BITS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan bitsadmin untuk list semua job secara detail
            cmd = "bitsadmin /list /allusers /verbose"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_BITS_QUERY: {str(e)}"

    def analyze_jobs(self, raw_data):
        anomalies = []
        if "GUID:" not in raw_data:
            return anomalies

        # Membagi output berdasarkan Job GUID
        jobs = raw_data.split("GUID:")
        for job in jobs[1:]:
            job_info = {}
            lines = job.splitlines()
            
            # Ekstraksi Display Name dan Remote URL
            display_name = ""
            remote_url = ""
            notification_cmd = ""
            
            for line in lines:
                if "DISPLAY:" in line: display_name = line.split("DISPLAY:")[1].strip()
                if "REMOTE:" in line: remote_url = line.split("REMOTE:")[1].strip()
                if "NOTIFICATION COMMAND LINE:" in line: notification_cmd = line.split("NOTIFICATION COMMAND LINE:")[1].strip()

            # Heuristik: Tandai job dengan Notification Command (Persistensi) atau URL non-internal
            if notification_cmd and notification_cmd.lower() != "none":
                anomalies.append({
                    "job_name": display_name,
                    "command": notification_cmd,
                    "risk": "SUSPICIOUS_EXECUTION_HOOK"
                })
            
            if remote_url and any(ext in remote_url.lower() for ext in [".exe", ".ps1", ".vbs", ".bat"]):
                anomalies.append({
                    "job_name": display_name,
                    "url": remote_url,
                    "risk": "POTENTIAL_PAYLOAD_DOWNLOAD"
                })

        return anomalies

    def execute_audit(self):
        raw_output = self.get_bits_jobs()
        threats = self.analyze_jobs(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "findings": threats,
            "raw_summary": raw_output[:500] if raw_output else "No Jobs"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] BITS Subsystem Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali BITS ditemukan: {t.get('command') or t.get('url')}")
        else:
            print("[SAFE] Tidak ditemukan BITS jobs yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = BITSIntegritySentinel()
    sentinel.execute_audit()
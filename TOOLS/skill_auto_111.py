# auto_111
import subprocess
import json
import os
import re
from datetime import datetime

class BITSSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "bits_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_bits_jobs(self):
        print(f"[BITS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan bitsadmin untuk list semua job secara detail
            cmd = "bitsadmin /list /allusers /verbose"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return result.stdout
        except Exception as e:
            print(f"[!] Error accessing BITS: {e}")
            return ""

    def analyze_bits_output(self, raw_data):
        anomalies = []
        # Mencari blok job dan ekstrak notifikasi perintah eksekusi
        jobs = raw_data.split("GUID:")
        for job in jobs[1:]:
            job_guid = job.splitlines()[0].strip()
            # Mencari properti NOTIFICATION COMMAND LINE
            cmd_match = re.search(r"NOTIFICATION COMMAND LINE:\s+(.*)", job)
            if cmd_match:
                notification_cmd = cmd_match.group(1).strip()
                if notification_cmd and notification_cmd.lower() != "none":
                    anomalies.append({
                        "guid": job_guid,
                        "command": notification_cmd,
                        "risk": "SUSPICIOUS_BITS_NOTIFICATION_HOOK"
                    })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_bits_jobs()
        threats = self.analyze_bits_output(raw_data)
        
        status = "CRITICAL" if threats else "STABLE"
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "summary": "Audit Background Intelligent Transfer Service Persistence"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] BITS Subsystem Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: BITS Persistence Trigger Terdeteksi: {t['command']}")
        else:
            print("[SAFE] Tidak ditemukan pekerjaan BITS dengan notification hook mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = BITSSentinel()
    sentinel.execute_audit()
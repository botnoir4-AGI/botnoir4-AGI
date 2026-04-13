# auto_150
import os
import json
import subprocess
from datetime import datetime

class TaskIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "scheduled_task_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_tasks(self):
        print(f"[TASK_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan schtasks untuk mendapatkan daftar tugas dalam format CSV
        try:
            cmd = "schtasks /query /fo csv /v"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            # Heuristik deteksi: Command yang mengandung bypass, hidden, atau download
            suspicious_keywords = ["-enc", "-encodedcommand", "bypass", "hidden", "http", "temp", "appdata"]
            binary_proxies = ["mshta.exe", "rundll32.exe", "regsvr32.exe", "certutil.exe"]
            
            lines = result.stdout.splitlines()
            for line in lines[1:]:
                # Parsing CSV sederhana
                if any(key in line.lower() for key in suspicious_keywords) or \
                   any(proxy in line.lower() for proxy in binary_proxies):
                    findings.append({
                        "raw_data": line,
                        "risk": "SUSPICIOUS_EXECUTION_COMMAND"
                    })
        except Exception as e:
            print(f"[!] Error querying Scheduled Tasks: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_tasks()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Scheduled Tasks & Binary Proxy Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Task Scheduler Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi Task Mencurigakan: {a['raw_data'][:150]}...")
        else:
            print("[SAFE] Tidak ditemukan Scheduled Tasks yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = TaskIntegrityAuditor()
    sentinel.execute_audit()
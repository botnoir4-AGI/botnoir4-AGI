# auto_61
import subprocess
import json
import os
import re
from datetime import datetime

class TaskSchedulerSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "task_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_scheduled_tasks(self):
        print(f"[TASK_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan schtasks untuk mendapatkan daftar tugas dalam format CSV agar mudah diparsing
            # Fokus pada tugas yang tidak dibuat oleh Author: Microsoft
            cmd = 'schtasks /query /fo CSV /v'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=45, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_tasks(self, raw_data):
        anomalies = []
        suspicious_keywords = ["powershell", "encodedcommand", "bypass", "temp", "appdata", "wscript", "cscript"]
        
        # Parsing CSV sederhana (skip header)
        lines = raw_data.strip().splitlines()
        if len(lines) < 2: return anomalies

        for line in lines[1:]:
            line_lower = line.lower()
            # Heuristik: Abaikan tugas Microsoft untuk mengurangi false positive
            if "microsoft" in line_lower: continue
            
            if any(kw in line_lower for kw in suspicious_keywords):
                anomalies.append({
                    "task_entry": line.strip(),
                    "risk": "SUSPICIOUS_EXECUTION_TASK",
                    "reason": "Task running scripts from user directories or using obfuscated commands"
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_scheduled_tasks()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit Tasks: {raw_output}")
            return

        threats = self.analyze_tasks(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_tasks": threats,
            "mission_status": "MONITORING_EXPONENTIAL"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Task Scheduler Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Task mencurigakan ditemukan: {t['task_entry'][:150]}...")
        else:
            print("[SAFE] Tidak ditemukan Scheduled Tasks non-Microsoft yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = TaskSchedulerSentinel()
    sentinel.execute_audit()
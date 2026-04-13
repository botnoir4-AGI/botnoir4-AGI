# auto_203
import subprocess
import json
import os
import re
from datetime import datetime

class UMBRA_TaskSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "scheduled_task_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_scheduled_tasks(self):
        print(f"[TASK_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan schtasks untuk ekspor CSV agar mudah diparsing tanpa dependency eksternal
        try:
            cmd = 'schtasks /query /fo CSV /v'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.splitlines()
                header = lines[0].replace('"', '').split(',')
                for line in lines[1:]:
                    parts = re.findall(r'"([^"]*)"', line)
                    if len(parts) >= len(header):
                        task_dict = dict(zip(header, parts))
                        findings.append(task_dict)
        except Exception as e:
            print(f"[!] Task Scan Error: {e}")
            
        return findings

    def execute_audit(self):
        tasks = self.scan_scheduled_tasks()
        
        # Logika Kasualitas: Deteksi Task yang menjalankan script dari folder User atau downloaders
        status = "STABLE"
        anomalies = []
        
        suspicious_keywords = ["powershell", "cmd", "temp", "appdata", "wscript", "cscript", "bitsadmin", "certutil"]
        trusted_authors = ["Microsoft", "Google", "Adobe"]

        for task in tasks:
            task_name = task.get("TaskName", "").lower()
            task_run = task.get("Task To Run", "").lower()
            author = task.get("Author", "")

            # Filter: Fokus pada task yang bukan default sistem
            if not any(ta.lower() in author.lower() for ta in trusted_authors):
                # Deteksi keyword mencurigakan dalam perintah eksekusi
                if any(kw in task_run for kw in suspicious_keywords):
                    status = "CRITICAL"
                    anomalies.append({
                        "name": task.get("TaskName"),
                        "run": task.get("Task To Run"),
                        "trigger": task.get("Trigger Type")
                    })

        report = {
            "cycle": 203,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_tasks": len(tasks),
            "anomalies": anomalies,
            "meta": "Scheduled Task Persistence & Logic Hijacking Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Task Scheduler Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Task '{a['name']}' menjalankan perintah mencurigakan: {a['run']}")
        else:
            print("[SAFE] Tidak ditemukan persistensi Task Scheduler yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_TaskSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 203 Selesai. Mekanisme persistensi berkala dalam kendali.")
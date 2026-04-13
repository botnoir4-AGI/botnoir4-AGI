# auto_37
import subprocess
import json
import os
import csv
from datetime import datetime

class TaskIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "task_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_scheduled_tasks(self):
        print(f"[TASK_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil daftar task dalam format CSV untuk parsing presisi
            cmd = 'schtasks /query /fo CSV /v'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_tasks(self, raw_csv):
        anomalies = []
        # Menggunakan csv reader untuk menangani data terstruktur
        lines = raw_csv.strip().splitlines()
        if not lines:
            return []

        reader = csv.DictReader(lines)
        
        # Heuristik: Task mencurigakan berdasarkan lokasi executable atau nama aneh
        suspicious_keywords = ["temp", "appdata", "powershell", "vbs", "cmd /c", "base64", "downloads"]
        
        for row in reader:
            task_name = row.get("TaskName", "").lower()
            task_to_run = row.get("Task To Run", "").lower()
            author = row.get("Author", "").lower()

            # Filter: Deteksi perintah shell atau lokasi file tidak standar
            is_suspicious = any(kw in task_to_run for kw in suspicious_keywords)
            
            # Deteksi: Task tanpa Author atau Author mencurigakan
            if is_suspicious or (author == "" and "microsoft" not in task_name):
                anomalies.append({
                    "task_name": row.get("TaskName"),
                    "command": row.get("Task To Run"),
                    "author": row.get("Author"),
                    "last_run": row.get("Last Run Time"),
                    "risk": "SUSPICIOUS_EXECUTION_OR_AUTHOR"
                })
        
        return anomalies

    def execute_audit(self):
        raw_data = self.get_scheduled_tasks()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit Task: {raw_data}")
            return

        threats = self.analyze_tasks(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "detected_tasks": threats,
            "total_tasks_scanned": len(raw_data.splitlines()) - 1
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Task Scheduler Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Task '{t['task_name']}' menjalankan: {t['command']}")
        else:
            print("[SAFE] Tidak ada Scheduled Task yang mencurigakan terdeteksi.")

        print(f"[AUDIT_COMPLETE] Log tersimpan di {self.log_file}")

if __name__ == "__main__":
    sentinel = TaskIntegritySentinel()
    sentinel.execute_audit()
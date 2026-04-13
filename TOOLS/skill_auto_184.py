# auto_184
import subprocess
import json
import os
import csv
from datetime import datetime

class UMBRA_TaskSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "task_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_scheduled_tasks(self):
        print(f"[TASK_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Command schtasks untuk mendapatkan semua task dalam format CSV
        try:
            cmd = "schtasks /query /fo CSV /v"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.stdout:
                reader = csv.DictReader(result.stdout.splitlines())
                
                # Filter task yang mencurigakan (bukan author Microsoft atau tanpa author)
                for row in reader:
                    author = row.get("Author", "").lower()
                    task_name = row.get("TaskName", "")
                    action = row.get("Task To Run", "")
                    
                    # Logika Kasualitas: Identifikasi anomali pada author dan folder temp/appdata
                    is_suspicious = False
                    if "microsoft" not in author and author != "":
                        is_suspicious = True
                    if "temp" in action.lower() or "appdata" in action.lower():
                        is_suspicious = True
                        
                    if is_suspicious:
                        findings.append({
                            "task_name": task_name,
                            "author": author,
                            "command": action,
                            "status": row.get("Status", "Unknown"),
                            "last_run": row.get("Last Run Time", "Never")
                        })
        except Exception as e:
            print(f"[!] Task Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_scheduled_tasks()
        status = "CRITICAL" if len(anomalies) > 0 else "STABLE"
        
        report = {
            "cycle": 184,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies_count": len(anomalies),
            "findings": anomalies,
            "meta": "Scheduled Task Persistence Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Task Scheduler Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Task Mencurigakan! Name: {a['task_name']} | Cmd: {a['command']}")
        else:
            print("[SAFE] Tidak ditemukan Task Scheduler persistence yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_TaskSentinel()
    sentinel.execute_audit()
    print(f"[FINALITAS] Audit Siklus 184 selesai. Evolusi berlanjut.")
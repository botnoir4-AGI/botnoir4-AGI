# auto_256
import os
import json
import winreg
import subprocess
from datetime import datetime

class UMBRA_Startup_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "startup_integrity_v256.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_registry_run_keys(self):
        # Memeriksa lokasi persistensi startup paling umum di Registry
        results = []
        paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce")
        ]
        
        for hkey, subkey in paths:
            try:
                with winreg.OpenKey(hkey, subkey) as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        name, value, _ = winreg.EnumValue(key, i)
                        results.append({"key": subkey, "name": name, "cmd": value})
            except Exception:
                continue
        return results

    def audit_scheduled_tasks(self):
        # Mendeteksi Task Scheduler yang menjalankan skrip di direktori mencurigakan
        tasks = []
        try:
            cmd = 'schtasks /query /fo csv /v'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = res.stdout.splitlines()
            for line in lines[1:]:
                if any(p in line.lower() for p in [".ps1", ".vbs", ".bat", "temp", "appdata"]):
                    tasks.append(line.strip())
        except Exception:
            pass
        return tasks

    def execute_evolution(self):
        print(f"[UMBRA_STARTUP_AUDIT] Memulai Siklus 256: Audit Persistensi Startup.")
        
        run_keys = self.audit_registry_run_keys()
        suspicious_tasks = self.audit_scheduled_tasks()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Persistensi yang tidak dikenal adalah sabotase kedaulatan masa depan.
        known_good = ["securityhealth", "onedrive", "igfx", "vmware", "box", "dropbox"]
        for item in run_keys:
            if not any(good in item['name'].lower() for good in known_good):
                if any(bad in item['cmd'].lower() for bad in ["temp", "powershell", "-enc", "wscript"]):
                    status = "CRITICAL"
                    anomalies.append(f"SUSPICIOUS_RUN_KEY: {item['name']} -> {item['cmd']}")

        if suspicious_tasks:
            if status != "CRITICAL": status = "CAUTION"
            anomalies.append(f"SUSPICIOUS_SCHEDULED_TASKS: Found {len(suspicious_tasks)} potential triggers.")

        report = {
            "cycle": 256,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "startup_map": {
                "registry_run_count": len(run_keys),
                "registry_details": run_keys,
                "suspicious_tasks_count": len(suspicious_tasks)
            },
            "meta": "Auto-Run & Task Persistence Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Persistence Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan jejak persistensi startup yang mencurigakan.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 256 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Startup_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 256 Selesai. Mekanisme startup tervalidasi.")
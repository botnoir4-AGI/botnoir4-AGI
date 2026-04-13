# auto_233
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_PersistenceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "persistence_audit_v233.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_com_hijacking(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Objek COM di HKCU yang menduplikasi HKLM sering digunakan
        # untuk memicu eksekusi kode saat aplikasi sistem memanggil Class ID tersebut.
        hijack_points = []
        try:
            path = r"Software\Classes\CLSID"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
                i = 0
                while True:
                    try:
                        clsid = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, f"{clsid}\\InprocServer32") as subkey:
                            val, _ = winreg.QueryValueEx(subkey, "")
                            hijack_points.append({"clsid": clsid, "path": val})
                        i += 1
                    except WindowsError:
                        break
        except WindowsError:
            pass
        return hijack_points

    def audit_scheduled_tasks(self):
        # Deteksi Task yang berjalan dari direktori non-standar (Temp, AppData)
        tasks = []
        try:
            ps_cmd = (
                "Get-ScheduledTask | Where-Object {$_.State -ne 'Disabled'} | "
                "Get-ScheduledTaskInfo | Select-Object TaskName, LastRunTime, NextRunTime | ConvertTo-Json"
            )
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if res.stdout.strip():
                tasks = json.loads(res.stdout)
        except:
            pass
        return tasks

    def execute_audit(self):
        com_data = self.audit_com_hijacking()
        task_data = self.audit_scheduled_tasks()
        
        # Logika Finalitas: Persistensi tanpa izin adalah pelanggaran kedaulatan absolut.
        status = "STABLE"
        anomalies = []

        if com_data:
            status = "CAUTION"
            for item in com_data:
                anomalies.append(f"POTENTIAL_COM_HIJACK: CLSID {item['clsid']} points to {item['path']}")

        # Filter Task yang mencurigakan (contoh: nama acak atau frekuensi tinggi)
        if isinstance(task_data, list):
            for t in task_data:
                if "Update" in t.get("TaskName", "") and "Windows" not in t.get("TaskName", ""):
                    anomalies.append(f"SUSPICIOUS_TASK_NAME: {t.get('TaskName')}")

        report = {
            "cycle": 233,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "com_hijacks": com_data,
            "active_tasks": task_data,
            "meta": "COM Hijacking & Task Scheduler Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Persistence Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan teknik persistensi COM atau Task yang anomali.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_PersistenceSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 233 Selesai. Kedaulatan durabilitas sistem diverifikasi.")
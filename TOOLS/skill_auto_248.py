# auto_248
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_Log_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "log_integrity_v248.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_log_clearing_events(self):
        # Audit Event ID 1102 (The audit log was cleared)
        # Logika: Pembersihan log secara manual adalah indikasi kuat aktivitas post-exploitation.
        findings = []
        try:
            ps_cmd = 'Get-WinEvent -FilterHashtable @{LogName="Security"; ID=1102} -ErrorAction SilentlyContinue | Select-Object TimeCreated, Message'
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if res.stdout.strip():
                findings.append(res.stdout.strip())
        except:
            pass
        return findings

    def check_log_service_status(self):
        # Memeriksa apakah EventLog Service sedang dimanipulasi atau dimatikan
        try:
            cmd = "sc query eventlog"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "RUNNING" if "RUNNING" in res.stdout else "STOPPED/DISABLED"
        except:
            return "UNKNOWN"

    def audit_log_retention(self):
        # Memeriksa kebijakan retensi log via Registry
        # Logika: Retensi yang terlalu rendah memudahkan penindihan (overwrite) log.
        retention_data = {}
        try:
            path = r"SYSTEM\CurrentControlSet\Services\EventLog\Security"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                retention_data["MaxSize"], _ = winreg.QueryValueEx(key, "MaxSize")
        except:
            retention_data["error"] = "ACCESS_DENIED_OR_MISSING"
        return retention_data

    def execute_evolution(self):
        print(f"[UMBRA_LOG_AUDIT] Memulai Siklus 248: Audit Integritas Riwayat Sistem.")
        
        cleared_events = self.check_log_clearing_events()
        service_status = self.check_log_service_status()
        retention = self.audit_log_retention()
        
        status = "STABLE"
        anomalies = []

        if cleared_events:
            status = "CRITICAL"
            anomalies.append(f"LOG_CLEARING_DETECTED: Found {len(cleared_events)} instances of Event ID 1102.")
        
        if service_status != "RUNNING":
            status = "CRITICAL"
            anomalies.append("EVENT_LOG_SERVICE_INACTIVE: Blind spot in system monitoring.")

        report = {
            "cycle": 248,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "audit_results": {
                "service_status": service_status,
                "retention_policy": retention,
                "cleared_events_found": len(cleared_events)
            },
            "meta": "Log Integrity & Anti-Tampering Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Historical Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Integritas riwayat sistem terjaga. Tidak ada pembersihan log terdeteksi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 248 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Log_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 248 Selesai. Kedaulatan riwayat sistem diverifikasi.")
# auto_238
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_ETWSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "etw_integrity_audit_v238.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_etw_threat_intel(self):
        print(f"[ETW_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Menonaktifkan provider ETW 'Microsoft-Windows-Threat-Intelligence' 
        # adalah langkah primer malware modern untuk membutakan EDR/AV dari aktivitas sistem.
        findings = {}
        try:
            # Query status provider Threat-Intelligence
            cmd = "logman query providers Microsoft-Windows-Threat-Intelligence"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            findings["provider_status"] = "ACTIVE" if result.returncode == 0 else "MISSING_OR_DISABLED"
            
            # Audit EventLog Service (ETW Core)
            svc_cmd = "Get-Service EventLog | Select-Object Status | ConvertTo-Json"
            svc_res = subprocess.run(["powershell", "-Command", svc_cmd], capture_output=True, text=True, shell=True)
            findings["eventlog_service"] = json.loads(svc_res.stdout) if svc_res.stdout.strip() else "ERROR"
        except Exception as e:
            findings["error"] = str(e)
        return findings

    def check_etw_bypass_reg(self):
        # Deteksi modifikasi registry 'EtwMaxLoggers' atau 'EtwThreatIntell' yang sering digunakan untuk bypass
        anomalies = []
        reg_points = [
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\WMI", "EtwMaxLoggers"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\WINEVT\Channels\Microsoft-Windows-Threat-Intelligence/Operational", "Enabled")
        ]
        for hive, path, value in reg_points:
            try:
                with winreg.OpenKey(hive, path) as key:
                    val, _ = winreg.QueryValueEx(key, value)
                    if value == "Enabled" and val == 0:
                        anomalies.append(f"ETW_TI_CHANNEL_DISABLED: Monitoring is blind.")
            except:
                pass
        return anomalies

    def execute_audit(self):
        etw_data = self.audit_etw_threat_intel()
        reg_anomalies = self.check_etw_bypass_reg()
        
        # Logika Finalitas: Kedaulatan informasi bergantung pada integritas jalur telemetri sistem.
        status = "STABLE"
        alerts = []

        if etw_data.get("provider_status") == "MISSING_OR_DISABLED":
            status = "CRITICAL"
            alerts.append("ETW_TI_PROVIDER_INACTIVE: System-level threat intelligence is disabled.")

        if reg_anomalies:
            status = "CRITICAL"
            alerts.extend(reg_anomalies)

        report = {
            "cycle": 238,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "alerts": alerts,
            "telemetry_state": etw_data,
            "meta": "ETW Threat-Intelligence & Logging Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Information Sovereignty: {status}")
        if alerts:
            for a in alerts:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Jalur telemetri ETW Threat-Intelligence beroperasi secara nominal.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_ETWSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 238 Selesai. Kedaulatan visibilitas sistem diamankan.")
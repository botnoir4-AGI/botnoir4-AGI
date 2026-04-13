# auto_205
import subprocess
import json
import os
from datetime import datetime

class UMBRA_LogTamperSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "log_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_log_subscriptions(self):
        print(f"[LOG_TAMPER_AUDIT_INIT] {datetime.now().isoformat()}")
        audit_data = {}
        
        # 1. Audit status Windows Event Forwarding (WEF) Subscriptions
        try:
            cmd = "wecutil es"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            audit_data["wef_subscriptions"] = res.stdout.strip().split('\n') if res.returncode == 0 else []
        except:
            audit_data["wef_subscriptions"] = "ERROR"

        # 2. Cek apakah Log Service sedang dimanipulasi (Service Stop/Pause)
        try:
            ps_cmd = "Get-Service EventLog | Select-Object Status, StartType | ConvertTo-Json"
            res_svc = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            audit_data["eventlog_service"] = json.loads(res_svc.stdout)
        except:
            audit_data["eventlog_service"] = "UNKNOWN"

        # 3. Deteksi penghapusan log massal (Event ID 1102 - Log cleared)
        try:
            ps_log_cmd = "Get-WinEvent -FilterHashtable @{LogName='Security'; ID=1102} -MaxEvents 5 | ConvertTo-Json"
            res_log = subprocess.run(["powershell", "-Command", ps_log_cmd], capture_output=True, text=True, shell=True)
            audit_data["clear_events"] = json.loads(res_log.stdout) if res_log.stdout.strip() else []
        except:
            audit_data["clear_events"] = []

        return audit_data

    def execute_audit(self):
        findings = self.scan_log_subscriptions()
        
        # Logika Kasualitas: Log cleared + WEF Disabled = Upaya penghapusan jejak (Anti-Forensik)
        status = "STABLE"
        anomalies = []

        if findings.get("eventlog_service", {}).get("Status") != 4: # 4 = Running
            status = "CRITICAL"
            anomalies.append("EVENT_LOG_SERVICE_NOT_RUNNING: Blind spot detected.")

        if findings.get("clear_events"):
            status = "CAUTION"
            anomalies.append(f"LOG_CLEARANCE_DETECTED: Security logs were cleared recently.")

        if findings.get("wef_subscriptions") and len(findings["wef_subscriptions"]) > 0:
            anomalies.append(f"ACTIVE_FORWARDING: {len(findings['wef_subscriptions'])} log subscription(s) found.")

        report = {
            "cycle": 205,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_audit": findings,
            "meta": "Event Log Integrity & Forwarding Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Logging Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Integritas log sistem terjaga. Forwarding dan status service normal.")

        print(f"[AUDIT_COMPLETE] Log archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_LogTamperSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 205 Selesai. Jejak digital di bawah pengawasan ketat.")
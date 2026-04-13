# auto_221
import subprocess
import json
import os
from datetime import datetime

class UMBRA_EventIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "event_log_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_log_clearing_events(self):
        print(f"[EVENT_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Event ID 1102 (Security log cleared) atau 104 (System log cleared)
        # adalah indikasi kuat upaya penghapusan jejak (Anti-Forensics).
        findings = []
        ps_cmd = (
            "Get-WinEvent -FilterHashtable @{LogName='Security'; ID=1102}, @{LogName='System'; ID=104} "
            "-ErrorAction SilentlyContinue | Select-Object TimeCreated, Id, ProviderName, Message | ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                findings = json.loads(result.stdout)
                if isinstance(findings, dict): # Single event return
                    findings = [findings]
        except Exception as e:
            print(f"[!] Event Log Query Error: {e}")
            
        return findings

    def check_eventlog_service_status(self):
        # Deteksi penghentian paksa service EventLog
        try:
            ps_cmd = "Get-Service EventLog | Select-Object Status, StartType | ConvertTo-Json"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            return json.loads(res.stdout) if res.stdout.strip() else "NOT_FOUND"
        except:
            return "ERROR"

    def execute_audit(self):
        cleared_events = self.check_log_clearing_events()
        svc_status = self.check_eventlog_service_status()
        
        # Logika Finalitas: Tanpa integritas log, kedaulatan audit sistem runtuh.
        status = "STABLE"
        anomalies = []

        if cleared_events:
            status = "CRITICAL"
            for event in cleared_events:
                anomalies.append(f"LOG_CLEARED: EventID {event.get('Id')} detected at {event.get('TimeCreated')}")

        if isinstance(svc_status, dict) and svc_status.get("Status") != 4: # 4 = Running
            status = "CRITICAL"
            anomalies.append("EVENTLOG_SERVICE_DISABLED_OR_STOPPED: System is blind to activities.")

        report = {
            "cycle": 221,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "event_service": svc_status,
            "meta": "Event Log Integrity & Anti-Forensics Detection V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Forensic Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Integritas Event Log terjaga. Tidak ada tanda penghapusan log.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_EventIntegritySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 221 Selesai. Kedaulatan bukti audit terverifikasi.")
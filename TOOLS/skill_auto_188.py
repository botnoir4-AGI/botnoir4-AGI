# auto_188
import subprocess
import json
import os
from datetime import datetime

class UMBRA_LogSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "event_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_security_logs(self):
        print(f"[LOG_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Mencari Event ID 4624 (Logon) yang mencurigakan (Logon Type 3 - Network atau 10 - RDP)
        # Serta Event ID 4625 (Failed Logon)
        ps_cmd = (
            "Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4624,4625} -MaxEvents 50 | "
            "Select-Object TimeCreated, Id, @{n='IpAddress';e={$_.Properties[18].Value}}, "
            "@{n='TargetUser';e={$_.Properties[5].Value}} | ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                findings = data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"[!] Log Query Error: {e}")
            
        return findings

    def execute_audit(self):
        log_data = self.scan_security_logs()
        
        # Analisis Kasualistas: Identifikasi anomali IP eksternal atau kegagalan login beruntun
        failed_attempts = [l for l in log_data if l.get("Id") == 4625]
        remote_logons = [l for l in log_data if l.get("IpAddress") and l.get("IpAddress") != "-" and l.get("IpAddress") != "127.0.0.1"]
        
        status = "STABLE"
        if len(failed_attempts) > 10 or len(remote_logons) > 0:
            status = "CAUTION"
            if any(l.get("TargetUser") == "Administrator" for l in failed_attempts):
                status = "CRITICAL"

        report = {
            "cycle": 188,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "failed_logon_count": len(failed_attempts),
            "remote_logons": remote_logons,
            "meta": "Windows Security Event Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Security Log Integrity: {status}")
        print(f"[DATA] Remote Logons Detected: {len(remote_logons)}")
        
        if remote_logons:
            for r in remote_logons:
                print(f"[!] ALERT: Koneksi Remote Terdeteksi! User: {r['TargetUser']} | IP: {r['IpAddress']}")
        
        if failed_attempts:
            print(f"[!] WARNING: Terdeteksi {len(failed_attempts)} kegagalan login.")

        print(f"[AUDIT_COMPLETE] Log audit tersimpan di: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_LogSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Audit Log Selesai. Kedaulatan akses dalam kendali penuh.")
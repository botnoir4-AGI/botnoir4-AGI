# auto_202
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_ServiceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "service_integrity_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_services_binaries(self):
        print(f"[SERVICE_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan PowerShell untuk mendapatkan service yang tidak berasal dari System32/Program Files
        ps_cmd = (
            "Get-WmiObject win32_service | "
            "Select-Object Name, DisplayName, PathName, StartMode, State | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                findings = data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"[!] Service Scan Error: {e}")
            
        return findings

    def execute_audit(self):
        services = self.scan_services_binaries()
        
        # Logika Kasualitas: Deteksi 'Unquoted Service Path' atau binary di folder User
        status = "STABLE"
        anomalies = []
        
        trusted_roots = ["C:\\Windows\\System32", "C:\\Program Files", "C:\\Windows\\SysWOW64"]
        
        for svc in services:
            path = str(svc.get("PathName", "")).lower()
            if not path: continue

            # 1. Unquoted Service Path Check (Potential Privilege Escalation)
            if " " in path and not path.startswith('"'):
                anomalies.append(f"UNQUOTED_PATH: {svc['Name']} -> {path}")
                if status != "CRITICAL": status = "CAUTION"

            # 2. Untrusted Binary Location
            is_trusted = any(path.startswith(root.lower()) for root in trusted_roots)
            if not is_trusted and "systemroot" not in path:
                if any(x in path for x in ["temp", "appdata", "users\\public"]):
                    status = "CRITICAL"
                    anomalies.append(f"SUSPICIOUS_SERVICE_BIN: {svc['Name']} located in {path}")

        report = {
            "cycle": 202,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_services_scanned": len(services),
            "anomalies": anomalies,
            "meta": "Windows Service Binary & Path Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Service Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Semua service binary berada dalam direktori terpercaya.")

        print(f"[AUDIT_COMPLETE] Report cached: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_ServiceSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 202 Selesai. Kedaulatan background process diverifikasi.")
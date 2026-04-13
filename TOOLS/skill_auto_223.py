# auto_223
import subprocess
import json
import os
from datetime import datetime

class UMBRA_SCMSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "scm_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_unquoted_paths(self):
        print(f"[SCM_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Unquoted Service Paths memungkinkan malware melakukan eksekusi 
        # melalui "interceptor" binary jika terdapat spasi pada jalur file tanpa tanda kutip.
        findings = []
        ps_cmd = (
            "Get-WmiObject -Class Win32_Service | "
            "Where-Object {$_.PathName -notlike '\"*' -and $_.PathName -like '* *' -and $_.PathName -notlike 'C:\\Windows\\*'} | "
            "Select-Object Name, PathName, StartMode | ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                findings = json.loads(result.stdout)
                if isinstance(findings, dict): findings = [findings]
        except Exception as e:
            print(f"[!] SCM Query Error: {e}")
            
        return findings

    def check_suspicious_services(self):
        # Deteksi service yang berjalan dari folder temp atau dengan nama acak/mencurigakan
        suspicious = []
        ps_cmd = (
            "Get-WmiObject -Class Win32_Service | "
            "Where-Object {$_.PathName -like '*temp*' -or $_.PathName -like '*appdata*'} | "
            "Select-Object Name, PathName, State | ConvertTo-Json"
        )
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                suspicious = json.loads(result.stdout)
                if isinstance(suspicious, dict): suspicious = [suspicious]
        except:
            pass
        return suspicious

    def execute_audit(self):
        unquoted = self.audit_unquoted_paths()
        suspicious = self.check_suspicious_services()
        
        # Logika Finalitas: Kedaulatan eksekusi privilege sistem terancam oleh konfigurasi path yang ambigu.
        status = "STABLE"
        anomalies = []

        if unquoted:
            status = "CAUTION"
            for s in unquoted:
                anomalies.append(f"UNQUOTED_SERVICE_PATH: Service '{s.get('Name')}' vulnerable to path interception.")

        if suspicious:
            status = "CRITICAL"
            for s in suspicious:
                anomalies.append(f"SUSPICIOUS_SERVICE_LOCATION: '{s.get('Name')}' running from {s.get('PathName')}")

        report = {
            "cycle": 223,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "unquoted_paths_count": len(unquoted),
            "suspicious_services": suspicious,
            "meta": "SCM Path Integrity & Service Location Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] SCM Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Service Control Manager bersih dari kerentanan unquoted paths.")

        print(f"[AUDIT_COMPLETE] Report cached: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_SCMSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 223 Selesai. Kedaulatan manajemen service diamankan.")
# auto_195
import subprocess
import json
import os
import re
from datetime import datetime

class UMBRA_TelemetrySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "telemetry_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_telemetry_endpoints(self):
        print(f"[TELEMETRY_AUDIT_INIT] {datetime.now().isoformat()}")
        audit_data = {}
        
        # 1. Cek status "Connected User Experiences and Telemetry" (DiagTrack) service
        try:
            cmd = "sc query DiagTrack"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            audit_data["diagtrack_status"] = "RUNNING" in res.stdout
        except:
            audit_data["diagtrack_status"] = "UNKNOWN"

        # 2. Audit HOSTS file untuk pengalihan traffic (Potential Sinkholing atau Exfiltration)
        try:
            hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
            with open(hosts_path, "r") as f:
                content = f.read()
                # Cari entri yang tidak dikomentari yang bukan localhost
                active_entries = re.findall(r"^\s*(\d+\.\d+\.\d+\.\d+)\s+([^\s#]+)", content, re.MULTILINE)
                audit_data["active_hosts_entries"] = active_entries
        except:
            audit_data["active_hosts_entries"] = "ACCESS_DENIED"

        # 3. Cek pengaturan Registry untuk 'AllowTelemetry'
        try:
            reg_cmd = 'reg query "HKLM\Software\Policies\Microsoft\Windows\DataCollection" /v AllowTelemetry'
            res_reg = subprocess.run(reg_cmd, capture_output=True, text=True, shell=True)
            audit_data["telemetry_level"] = res_reg.stdout.strip() if res_reg.returncode == 0 else "DEFAULT"
        except:
            audit_data["telemetry_level"] = "UNKNOWN"

        return audit_data

    def execute_audit(self):
        findings = self.scan_telemetry_endpoints()
        
        # Logika Kasualitas: Telemetry aktif + entry HOSTS tak dikenal = Risiko Exfiltration
        status = "STABLE"
        anomalies = []
        
        if findings.get("diagtrack_status") is True:
            status = "CAUTION"
            anomalies.append("Windows Telemetry (DiagTrack) is ACTIVE")
            
        hosts = findings.get("active_hosts_entries", [])
        if isinstance(hosts, list) and len(hosts) > 0:
            for ip, domain in hosts:
                if ip not in ["127.0.0.1", "::1"]:
                    status = "CRITICAL"
                    anomalies.append(f"NON_STANDARD_HOSTS_ENTRY: {domain} -> {ip}")

        report = {
            "cycle": 195,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_audit": findings,
            "meta": "Windows Telemetry & Data Path Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Telemetry Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Jalur telemetri dan resolusi host dalam parameter aman.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_TelemetrySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 195 selesai. Eksfiltrasi data pasif dalam pemantauan.")
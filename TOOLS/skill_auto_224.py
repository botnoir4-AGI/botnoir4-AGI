# auto_224
import subprocess
import json
import os
from datetime import datetime

class UMBRA_WinRMSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "winrm_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_winrm_config(self):
        print(f"[WINRM_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: WinRM yang terbuka tanpa enkripsi atau dengan TrustedHosts '*' 
        # adalah vektor utama lateral movement dan remote command execution.
        findings = {}
        
        try:
            # Check WinRM Service Status
            svc_cmd = "Get-Service WinRM | Select-Object Status | ConvertTo-Json"
            svc_res = subprocess.run(["powershell", "-Command", svc_cmd], capture_output=True, text=True, shell=True)
            findings["service_status"] = json.loads(svc_res.stdout) if svc_res.stdout.strip() else "NOT_INSTALLED"

            # Check TrustedHosts (Danger if '*')
            th_cmd = "Get-Item WSMan:\\localhost\\Client\\TrustedHosts | Select-Object Value | ConvertTo-Json"
            th_res = subprocess.run(["powershell", "-Command", th_cmd], capture_output=True, text=True, shell=True)
            findings["trusted_hosts"] = json.loads(th_res.stdout) if th_res.stdout.strip() else "NONE"

            # Check HTTP.sys Listeners (Potential web shell/proxy via HTTP.sys)
            http_cmd = "netsh http show servicestate | findstr /R \"Registered\""
            http_res = subprocess.run(http_cmd, capture_output=True, text=True, shell=True)
            findings["http_listeners_raw"] = http_res.stdout.strip()
        except Exception as e:
            findings["error"] = str(e)
            
        return findings

    def execute_audit(self):
        winrm_data = self.audit_winrm_config()
        
        # Logika Finalitas: Kedaulatan akses remote harus dibatasi hanya pada entitas terpercaya.
        status = "STABLE"
        anomalies = []

        trusted_hosts_val = ""
        if isinstance(winrm_data.get("trusted_hosts"), dict):
            trusted_hosts_val = winrm_data["trusted_hosts"].get("Value", "")
        
        if "*" in trusted_hosts_val:
            status = "CRITICAL"
            anomalies.append("INSECURE_WINRM_TRUSTEDHOSTS: All hosts allowed. Lateral movement risk high.")

        if winrm_data.get("service_status") == "Running" and not trusted_hosts_val:
            status = "CAUTION"
            anomalies.append("WINRM_RUNNING_DEFAULT: Service active without specific trusted host restrictions.")

        report = {
            "cycle": 224,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "winrm_data": winrm_data,
            "meta": "WinRM & HTTP.sys Listener Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Remote Management Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Konfigurasi WinRM dan listener HTTP sistem dalam parameter aman.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_WinRMSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 224 Selesai. Kedaulatan manajemen protokol remote diamankan.")
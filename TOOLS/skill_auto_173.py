# auto_173
import subprocess
import json
import os
from datetime import datetime

class WMIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_wmi_persistence(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # PowerShell command untuk menarik data binding WMI yang mencurigakan
        ps_cmd = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object @{n='Filter';e={$_.Filter.Name}}, @{n='Consumer';e={$_.Consumer.Name}} | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                # Normalisasi data ke list jika hanya satu entri ditemukan
                if isinstance(data, dict): data = [data]
                
                # Filter pola standar Microsoft yang sah
                trusted_patterns = ["scm event log filter", "bgtaskregistrationfilter"]
                
                for entry in data:
                    filter_name = str(entry.get("Filter", "")).lower()
                    if not any(tp in filter_name for tp in trusted_patterns):
                        findings.append({
                            "filter": entry.get("Filter"),
                            "consumer": entry.get("Consumer"),
                            "risk": "SUSPICIOUS_WMI_BINDING"
                        })
        except Exception as e:
            print(f"[!] WMI Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_wmi_persistence()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Fileless WMI Event Subscription Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: WMI Persistence Terdeteksi! Filter: {a['filter']} -> Consumer: {a['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan binding WMI yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIAuditor()
    sentinel.execute_audit()
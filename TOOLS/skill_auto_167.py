# auto_167
import subprocess
import json
import os
from datetime import datetime

class WMISentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_wmi_repository(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # PowerShell command untuk mengekstraksi binding WMI di namespace root\subscription
        ps_cmd = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object @{n='Filter';e={$_.Filter.Name}}, @{n='Consumer';e={$_.Consumer.Name}}, CreatorSID | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                # Standarisasi ke list
                bindings = data if isinstance(data, list) else [data]
                
                # Daftar putih (Whitelist) pola umum sistem yang sah
                trusted_filters = ["scm event log filter", "bgtaskregistrationfilter"]
                
                for b in bindings:
                    f_name = str(b.get("Filter", "")).lower()
                    if not any(tf in f_name for tf in trusted_filters):
                        findings.append({
                            "filter": b.get("Filter"),
                            "consumer": b.get("Consumer"),
                            "sid": b.get("CreatorSID"),
                            "risk": "UNAUTHORIZED_WMI_PERSISTENCE"
                        })
        except Exception as e:
            print(f"[!] WMI Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_wmi_repository()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Fileless WMI Persistence & Subscription Integrity"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: WMI Persistence Detected! Filter: {a['filter']} -> Consumer: {a['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan fileless persistence pada WMI.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMISentinel()
    sentinel.execute_audit()
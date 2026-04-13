# auto_147
import subprocess
import json
import os
from datetime import datetime

class WMISentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_wmi_bindings(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan PowerShell untuk query WMI Event Subscriptions
        ps_script = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object @{n='Consumer';e={$_.Consumer.Name}}, @{n='Filter';e={$_.Filter.Name}} | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict): data = [data]
                
                # Filter standar Windows yang biasanya aman
                trusted = ["scm event log filter", "bgtaskregistrationfilter"]
                
                for entry in data:
                    consumer = str(entry.get("Consumer", "")).lower()
                    if not any(t in consumer for t in trusted):
                        findings.append({
                            "consumer": entry.get("Consumer"),
                            "filter": entry.get("Filter"),
                            "risk": "SUSPICIOUS_WMI_PERSISTENCE"
                        })
        except Exception as e:
            print(f"[!] WMI Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_wmi_bindings()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "WMI Fileless Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Infrastructure: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: WMI Binding Tidak Dikenal: {a['consumer']} -> {a['filter']}")
        else:
            print("[SAFE] Tidak ditemukan fileless persistence pada repositori WMI.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMISentinel()
    sentinel.execute_audit()
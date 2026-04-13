# auto_152
import subprocess
import json
import os
from datetime import datetime

class WMIPersistenceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def query_wmi_bindings(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk menarik data binding filter-ke-consumer
        ps_cmd = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object @{n='Filter';e={$_.Filter.Name}}, @{n='Consumer';e={$_.Consumer.Name}}, CreatorSID | "
            "ConvertTo-Json"
        )
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, timeout=30)
            if result.stdout.strip():
                return json.loads(result.stdout)
            return []
        except Exception as e:
            print(f"[!] WMI Query Error: {e}")
            return []

    def execute_audit(self):
        bindings = self.query_wmi_bindings()
        if isinstance(bindings, dict):
            bindings = [bindings]

        anomalies = []
        # Daftar filter/consumer standar yang biasanya ada di sistem bersih
        trusted_patterns = ["scm event log filter", "bgtaskregistrationfilter", "asl_filter"]

        for b in bindings:
            filter_name = str(b.get("Filter", "")).lower()
            consumer_name = str(b.get("Consumer", "")).lower()
            
            if not any(tp in filter_name or tp in consumer_name for tp in trusted_patterns):
                anomalies.append(b)

        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "total_bindings": len(bindings)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: WMI Persistence Terdeteksi! Filter: {a.get('Filter')} -> Consumer: {a.get('Consumer')}")
        else:
            print("[SAFE] Tidak ditemukan fileless persistence pada WMI.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIPersistenceSentinel()
    sentinel.execute_audit()
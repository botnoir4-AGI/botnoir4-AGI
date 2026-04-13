# auto_128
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

    def query_wmi_persistence(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk menarik binding antara Filter dan Consumer
        ps_cmd = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
        )
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, timeout=30)
            if result.stdout:
                return json.loads(result.stdout)
            return []
        except Exception as e:
            print(f"[!] Error querying WMI: {e}")
            return []

    def execute_audit(self):
        bindings = self.query_wmi_persistence()
        anomalies = []
        
        # Konversi ke list jika hanya satu entri (PowerShell JSON output behavior)
        if isinstance(bindings, dict):
            bindings = [bindings]

        # Heuristik: WMI Consumer yang merujuk pada CommandLineEventConsumer atau ActiveScriptEventConsumer
        for binding in bindings:
            consumer_path = str(binding.get('Consumer', '')).lower()
            if "commandlineeventconsumer" in consumer_path or "activescripteventconsumer" in consumer_path:
                anomalies.append(binding)

        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "summary": f"Total WMI Bindings Scanned: {len(bindings)}"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi Potensi WMI Persistence: {a.get('Consumer')}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Consumer mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMISentinel()
    sentinel.execute_audit()
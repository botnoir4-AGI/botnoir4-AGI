# auto_123
import subprocess
import json
import os
from datetime import datetime

class WMIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_data(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk query namespace root\subscription
        queries = {
            "Filters": "Get-WmiObject -Namespace root\\subscription -Class __EventFilter",
            "Consumers": "Get-WmiObject -Namespace root\\subscription -Class __EventConsumer",
            "Bindings": "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding"
        }
        
        results = {}
        for key, query in queries.items():
            try:
                full_cmd = f"powershell -ExecutionPolicy Bypass -Command \"{query} | ConvertTo-Json\""
                proc = subprocess.run(full_cmd, capture_output=True, text=True, shell=True)
                if proc.stdout:
                    results[key] = json.loads(proc.stdout)
                else:
                    results[key] = []
            except Exception as e:
                results[key] = f"ERROR: {str(e)}"
        return results

    def analyze_persistence(self, data):
        anomalies = []
        consumers = data.get("Consumers", [])
        if isinstance(consumers, dict): consumers = [consumers]
        
        # Heuristik: Cari CommandLineEventConsumer atau ActiveScript yang mencurigakan
        for c in consumers:
            if not isinstance(c, dict): continue
            name = str(c.get("Name", "")).lower()
            cmd = str(c.get("CommandLineTemplate", "")).lower()
            script = str(c.get("ScriptText", "")).lower()
            
            # Deteksi keyword eksekusi tersamar (PowerShell, Base64, Hidden)
            if any(k in cmd or k in script for k in ["powershell", "iex", "-enc", "bypass", "vbs", "jscript", "hidden"]):
                anomalies.append({
                    "name": name,
                    "class": c.get("__CLASS"),
                    "payload_snippet": (cmd + script)[:150],
                    "risk": "SUSPICIOUS_WMI_PERSISTENCE"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_wmi_data()
        threats = self.analyze_persistence(raw_data)
        
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "counts": {k: len(v) if isinstance(v, list) else 0 for k, v in raw_data.items()}
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: WMI Persistence Terdeteksi: {t['name']} | Risk: {t['risk']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscription yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = WMIAuditor()
    auditor.execute_audit()
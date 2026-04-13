# auto_98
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

    def run_wmi_query(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Query namespace root\subscription untuk mendeteksi persistensi
        queries = {
            "Filter": "Get-WmiObject -Namespace root\\subscription -Class __EventFilter",
            "Consumer": "Get-WmiObject -Namespace root\\subscription -Class __EventConsumer",
            "Binding": "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding"
        }
        
        results = {}
        for key, cmd in queries.items():
            try:
                full_cmd = f"powershell -ExecutionPolicy Bypass -Command \"{cmd} | ConvertTo-Json\""
                proc = subprocess.run(full_cmd, capture_output=True, text=True, shell=True)
                if proc.stdout:
                    results[key] = json.loads(proc.stdout)
                else:
                    results[key] = []
            except Exception as e:
                results[key] = f"ERROR: {str(e)}"
        return results

    def analyze_payloads(self, data):
        anomalies = []
        consumers = data.get("Consumer", [])
        if isinstance(consumers, dict): consumers = [consumers] # Normalize single item
        
        # Heuristik: Cari CommandLineEventConsumer atau ActiveScriptEventConsumer yang mencurigakan
        for c in consumers:
            if not isinstance(c, dict): continue
            name = str(c.get("Name", "")).lower()
            cmd = str(c.get("CommandLineTemplate", "")).lower()
            script = str(c.get("ScriptText", "")).lower()
            
            # Deteksi keyword ofensif
            if any(k in cmd or k in script for k in ["powershell", "encodedcommand", "iex", "http", "-enc", "bypass"]):
                anomalies.append({
                    "name": name,
                    "type": c.get("__CLASS"),
                    "payload_snippet": (cmd + script)[:100],
                    "risk": "SUSPICIOUS_FILELESS_PERSISTENCE"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.run_wmi_query()
        threats = self.analyze_payloads(raw_data)
        
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "summary": {k: len(v) if isinstance(v, list) else 0 for k, v in raw_data.items()}
        }

        with open(self.log_file, "w") as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Terdeteksi WMI Persistence: {t['name']} | Risk: {t['risk']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscription yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMISentinel()
    sentinel.execute_audit()
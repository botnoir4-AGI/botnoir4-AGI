# auto_84
import subprocess
import json
import os
from datetime import datetime

class WMIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Namespace root\subscription adalah tempat utama persistensi WMI
        commands = {
            "Filters": "Get-WmiObject -Namespace root\\subscription -Class __EventFilter",
            "Consumers": "Get-WmiObject -Namespace root\\subscription -Class __EventConsumer",
            "Bindings": "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding"
        }
        
        results = {}
        for key, cmd in commands.items():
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
        # Pola deteksi: CommandLineEventConsumer yang mengandung powershell, certutil, atau encoded commands
        consumers = data.get("Consumers", [])
        if isinstance(consumers, dict): consumers = [consumers] # Handle single object
        
        for c in consumers:
            if not isinstance(c, dict): continue
            cmd_line = str(c.get("CommandLineTemplate", "")).lower()
            script_text = str(c.get("ScriptText", "")).lower()
            
            if any(keyword in cmd_line for keyword in ["powershell", "-enc", "certutil", "vbs", "jscript", "temp"]):
                anomalies.append({"type": "Suspicious_Consumer", "name": c.get("Name"), "content": cmd_line})
        
        return anomalies

    def execute_audit(self):
        wmi_data = self.get_wmi_subscriptions()
        threats = self.analyze_payloads(wmi_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "findings": threats,
            "raw_counts": {k: len(v) if isinstance(v, list) else 0 for k, v in wmi_data.items()}
        }

        with open(self.log_file, "w") as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Persistence Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Terdeteksi WMI Consumer Mencurigakan: {t['name']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscription yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    auditor = WMIAuditor()
    auditor.execute_audit()
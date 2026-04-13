# auto_70
import subprocess
import json
import os
from datetime import datetime

class WMIAuditSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_persistence(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # Namespace root/subscription adalah tempat umum untuk persistensi WMI
        commands = {
            "filters": "Get-WmiObject -Namespace root\\subscription -Class __EventFilter | Select-Object Name, Query",
            "consumers": "Get-WmiObject -Namespace root\\subscription -Class __EventConsumer | Select-Object Name, CommandLineTemplate, ScriptText",
            "bindings": "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | Select-Object Filter, Consumer"
        }
        
        for key, cmd in commands.items():
            try:
                full_cmd = f'powershell -Command "{cmd} | ConvertTo-Json"'
                result = subprocess.run(full_cmd, capture_output=True, text=True, timeout=30, shell=True)
                if result.stdout.strip():
                    findings[key] = json.loads(result.stdout)
                else:
                    findings[key] = []
            except Exception as e:
                findings[key] = f"ERROR: {str(e)}"
        
        return findings

    def analyze_findings(self, data):
        anomalies = []
        # Heuristik: WMI Consumer yang menjalankan PowerShell, certutil, atau script terenkripsi
        suspicious_keywords = ["powershell", "encodedcommand", "certutil", "vbs", "jscript", "temp", "appdata"]
        
        consumers = data.get("consumers", [])
        if isinstance(consumers, dict): consumers = [consumers] # Handle single object output
        
        for consumer in consumers:
            if isinstance(consumer, str): continue
            cmd_template = str(consumer.get("CommandLineTemplate", "")).lower()
            script_text = str(consumer.get("ScriptText", "")).lower()
            
            if any(kw in cmd_template for kw in suspicious_keywords) or any(kw in script_text for kw in suspicious_keywords):
                anomalies.append({
                    "name": consumer.get("Name"),
                    "type": "SUSPICIOUS_WMI_CONSUMER",
                    "details": cmd_template if cmd_template else "ActiveScriptDetected"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_wmi_persistence()
        threats = self.analyze_findings(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "detected_threats": threats,
            "raw_summary": {k: (len(v) if isinstance(v, list) else v) for k, v in raw_data.items()}
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Persistensi WMI Terdeteksi: {t['name']} -> {t['details']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Consumers yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIAuditSentinel()
    sentinel.execute_audit()
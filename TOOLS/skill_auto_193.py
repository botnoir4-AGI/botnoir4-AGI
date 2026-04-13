# auto_193
import subprocess
import json
import os
from datetime import datetime

class UMBRA_WMISentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "wmi_logic_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_wmi_persistence(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # Ekstraksi WMI Event Consumers (CommandLine, Script, Payload)
        ps_commands = {
            "CommandLineConsumers": "Get-WmiObject -Namespace root\\subscription -Class CommandLineEventConsumer | Select-Object Name, CommandLineTemplate, ExecutablePath | ConvertTo-Json",
            "ActiveScriptConsumers": "Get-WmiObject -Namespace root\\subscription -Class ActiveScriptEventConsumer | Select-Object Name, ScriptText, ScriptingEngine | ConvertTo-Json",
            "FilterToConsumerBindings": "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | Select-Object Filter, Consumer | ConvertTo-Json"
        }
        
        for key, cmd in ps_commands.items():
            try:
                result = subprocess.run(["powershell", "-Command", cmd], capture_output=True, text=True, shell=True)
                if result.stdout.strip():
                    data = json.loads(result.stdout)
                    findings[key] = data if isinstance(data, list) else [data]
                else:
                    findings[key] = []
            except Exception as e:
                findings[key + "_err"] = str(e)
                
        return findings

    def execute_audit(self):
        wmi_data = self.scan_wmi_persistence()
        
        # Logika Kasualitas: WMI Persistence sering digunakan malware fileless (e.g. Cobalt Strike, Emotet)
        anomalies = []
        status = "STABLE"
        
        # Deteksi CommandLine mencurigakan (PowerShell encoded, temp paths)
        for consumer in wmi_data.get("CommandLineConsumers", []):
            cmd_line = str(consumer.get("CommandLineTemplate", "")).lower()
            if any(x in cmd_line for x in ["-enc", "encodedcommand", "iex", "appdata", "temp"]):
                anomalies.append(f"SUSPICIOUS_WMI_COMMAND: {consumer.get('Name')} -> {cmd_line[:100]}...")
                status = "CRITICAL"

        # Deteksi Script Consumers (Biasanya tidak digunakan oleh sistem standar)
        if wmi_data.get("ActiveScriptConsumers"):
            status = "CRITICAL"
            for script in wmi_data.get("ActiveScriptConsumers", []):
                anomalies.append(f"WMI_SCRIPT_CONSUMER_DETECTED: {script.get('Name')}")

        report = {
            "cycle": 193,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_wmi_map": wmi_data,
            "meta": "Fileless WMI Event Hijacking Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan mekanisme WMI Event Subscription yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_WMISentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 193 Selesai. Vektor Fileless WMI di bawah kendali UMBRA.")
# auto_86
import subprocess
import json
import os
from datetime import datetime

class COMEventAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_event_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_com_subscriptions(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk mengakses IEventSystem guna mendapatkan daftar subscription
        ps_script = (
            "Get-WmiObject -Namespace root\\subscription -Class __EventConsumer | "
            "Select-Object Name, @{Name='Type';Expression={$_.__Class}}, CommandLineTemplate, ScriptText | "
            "ConvertTo-Json"
        )
        try:
            cmd = f'powershell -ExecutionPolicy Bypass -Command "{ps_script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_COM_QUERY: {str(e)}"

    def analyze_com_payloads(self, raw_json):
        anomalies = []
        if not raw_json or "ERROR" in raw_json:
            return anomalies
            
        try:
            data = json.loads(raw_json)
            items = data if isinstance(data, list) else [data]
            
            # Heuristik deteksi: Penggunaan interpreter atau downloaders di dalam COM Subscription
            patterns = ["powershell", "cmd.exe", "cscript", "wscript", "http", "certutil", "bitsadmin"]
            
            for item in items:
                content = (str(item.get("CommandLineTemplate", "")) + str(item.get("ScriptText", ""))).lower()
                if any(p in content for p in patterns):
                    anomalies.append({
                        "name": item.get("Name"),
                        "type": item.get("Type"),
                        "risk": "SUSPICIOUS_COM_PERSISTENCE",
                        "evidence": content[:100]
                    })
        except Exception as e:
            print(f"[!] Analysis Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_output = self.get_com_subscriptions()
        threats = self.analyze_com_payloads(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "findings": threats,
            "scan_meta": "COM+ Event System Persistence Check"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM+ Subsystem Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Subscription COM+ Mencurigakan: {t['name']}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada COM+ Event Subscriptions.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMEventAuditor()
    sentinel.execute_audit()
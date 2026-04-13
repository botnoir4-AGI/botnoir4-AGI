# auto_118
import subprocess
import json
import os
from datetime import datetime

class WMIPersistenceAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk query namespace root\subscription
        ps_script = """
        $Filter = Get-WmiObject -Namespace root\\subscription -Class __EventFilter
        $Consumer = Get-WmiObject -Namespace root\\subscription -Class __EventConsumer
        $Binding = Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding
        $Results = @{
            Filters = $Filter | Select-Object Name, Query
            Consumers = $Consumer | Select-Object Name, CommandLineTemplate, ScriptText, ExecutablePath
            Bindings = $Binding | Select-Object Filter, Consumer
        }
        $Results | ConvertTo-Json
        """
        try:
            result = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, timeout=60)
            if result.stdout:
                return json.loads(result.stdout)
            return {}
        except Exception as e:
            return {"error": str(e)}

    def execute_audit(self):
        data = self.get_wmi_subscriptions()
        anomalies = []
        
        consumers = data.get("Consumers", [])
        if isinstance(consumers, dict): consumers = [consumers]
        
        # Heuristik: Cari CommandLineEventConsumer atau ActiveScript yang mencurigakan
        for c in consumers:
            if not c: continue
            cmd = str(c.get("CommandLineTemplate", "")).lower()
            script = str(c.get("ScriptText", "")).lower()
            
            if any(k in cmd or k in script for k in ["powershell", "-enc", "iex", "vbs", "jscript", "bypass"]):
                anomalies.append({
                    "name": c.get("Name"),
                    "risk": "SUSPICIOUS_WMI_CONSUMER",
                    "details": cmd if cmd != "None" else "Embedded Script Detected"
                })

        status = "CRITICAL" if anomalies else "STABLE"
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "raw_counts": {k: len(v) if isinstance(v, list) else 1 for k, v in data.items() if v}
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: WMI Persistence Terdeteksi: {a['name']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscription mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIPersistenceAuditor()
    sentinel.execute_audit()
# auto_229
import subprocess
import json
import os
from datetime import datetime

class UMBRA_WMISentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: WMI Event Subscriptions (Filter, Consumer, Binding) 
        # adalah metode persistensi "fileless" yang sangat siluman di lingkungan Windows.
        findings = {"filters": [], "consumers": [], "bindings": []}
        
        try:
            # 1. Get __EventFilter
            cmd_filter = "Get-WmiObject -Namespace root\\subscription -Class __EventFilter | Select-Object Name, Query | ConvertTo-Json"
            res_filter = subprocess.run(["powershell", "-Command", cmd_filter], capture_output=True, text=True, shell=True)
            if res_filter.stdout.strip():
                findings["filters"] = json.loads(res_filter.stdout)

            # 2. Get EventConsumers (CommandLine & ActiveScript are most dangerous)
            cmd_consumer = "Get-WmiObject -Namespace root\\subscription -Class __EventConsumer | Select-Object Name, CommandLineTemplate, ScriptText | ConvertTo-Json"
            res_consumer = subprocess.run(["powershell", "-Command", cmd_consumer], capture_output=True, text=True, shell=True)
            if res_consumer.stdout.strip():
                findings["consumers"] = json.loads(res_consumer.stdout)

            # 3. Get FilterToConsumerBinding
            cmd_binding = "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | Select-Object Filter, Consumer | ConvertTo-Json"
            res_binding = subprocess.run(["powershell", "-Command", cmd_binding], capture_output=True, text=True, shell=True)
            if res_binding.stdout.strip():
                findings["bindings"] = json.loads(res_binding.stdout)

        except Exception as e:
            print(f"[!] WMI Query Error: {e}")
            
        return findings

    def execute_audit(self):
        wmi_data = self.audit_wmi_subscriptions()
        
        # Logika Finalitas: Kedaulatan runtime terancam jika ada pemicu (trigger) WMI yang tidak terdaftar.
        status = "STABLE"
        anomalies = []

        # Normalisasi ke list jika output JSON hanya satu objek
        for key in ["filters", "consumers", "bindings"]:
            if isinstance(wmi_data[key], dict):
                wmi_data[key] = [wmi_data[key]]

        # Deteksi Anomali: Consumer yang mengandung keyword mencurigakan
        suspicious_keywords = ["powershell", "cmd.exe", "scrcons", "base64", "hidden", "bypass"]
        
        for c in wmi_data["consumers"]:
            cmd_text = str(c.get("CommandLineTemplate", "")) + str(c.get("ScriptText", ""))
            if any(k in cmd_text.lower() for k in suspicious_keywords):
                status = "CRITICAL"
                anomalies.append(f"SUSPICIOUS_WMI_CONSUMER: '{c.get('Name')}' contains execution keywords.")

        if len(wmi_data["bindings"]) > 0 and status == "STABLE":
            status = "CAUTION"
            anomalies.append(f"WMI_PERSISTENCE_FOUND: {len(wmi_data['bindings'])} active event bindings identified.")

        report = {
            "cycle": 229,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "wmi_inventory": wmi_data,
            "meta": "WMI Event Subscription & Fileless Persistence Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Runtime Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan langganan event WMI yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_WMISentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 229 Selesai. Kedaulatan persistensi sistem diverifikasi.")
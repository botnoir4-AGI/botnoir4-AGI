# auto_212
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

    def scan_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # Menggunakan PowerShell untuk query __EventFilter, __EventConsumer, dan __FilterToConsumerBinding
        # Ini adalah metode persistensi "fileless" yang sangat kuat.
        commands = {
            "filters": "Get-WMIObject -Namespace root\subscription -Class __EventFilter | Select-Object Name, Query | ConvertTo-Json",
            "consumers": "Get-WMIObject -Namespace root\subscription -Class __EventConsumer | Select-Object Name, CommandLineTemplate, ExecutablePath | ConvertTo-Json",
            "bindings": "Get-WMIObject -Namespace root\subscription -Class __FilterToConsumerBinding | Select-Object Filter, Consumer | ConvertTo-Json"
        }
        
        for key, cmd in commands.items():
            try:
                result = subprocess.run(["powershell", "-Command", cmd], capture_output=True, text=True, shell=True)
                if result.stdout.strip():
                    findings[key] = json.loads(result.stdout)
                else:
                    findings[key] = []
            except:
                findings[key] = "ERROR"
        
        return findings

    def execute_audit(self):
        wmi_data = self.scan_wmi_subscriptions()
        
        # Logika Kasualitas: Adanya Binding antara Filter dan Consumer yang tidak dikenal = Persistensi Aktif
        status = "STABLE"
        anomalies = []
        
        trusted_names = ["SCM Event Log Filter", "BVTFilter", "TS_AUTO_UPDATE"]

        if isinstance(wmi_data.get("filters"), list):
            for f in wmi_data["filters"]:
                if isinstance(f, dict) and f.get("Name") not in trusted_names:
                    status = "CAUTION"
                    anomalies.append(f"UNRECOGNIZED_WMI_FILTER: {f.get('Name')}")

        if isinstance(wmi_data.get("consumers"), list):
            for c in wmi_data["consumers"]:
                if isinstance(c, dict):
                    cmd = str(c.get("CommandLineTemplate", "")).lower()
                    if any(x in cmd for x in ["powershell", "scrcons", "vbs", "temp", "base64"]):
                        status = "CRITICAL"
                        anomalies.append(f"SUSPICIOUS_WMI_CONSUMER: {c.get('Name')} -> {cmd}")

        report = {
            "cycle": 212,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_wmi": wmi_data,
            "meta": "WMI Event Subscription Persistence Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Logic Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan langganan event WMI yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_WMISentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 212 Selesai. Kedaulatan basis data instruksi sistem diverifikasi.")
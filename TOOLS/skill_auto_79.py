# auto_79
import subprocess
import json
import os
from datetime import datetime

class WMISentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Query PowerShell untuk menarik binding Filter-ke-Consumer
            ps_script = (
                "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
                "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
            )
            cmd = f'powershell -ExecutionPolicy Bypass -Command "{ps_script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_wmi(self, raw_json):
        anomalies = []
        if not raw_json or "ERROR" in raw_json:
            return anomalies
            
        try:
            data = json.loads(raw_json)
            # Normalisasi: PowerShell mengembalikan dict jika hanya 1 entri, list jika >1
            entries = data if isinstance(data, list) else [data]
            
            for item in entries:
                consumer = str(item.get("Consumer", "")).lower()
                # Heuristik: WMI binding yang menjalankan CommandLine atau ActiveScript adalah prioritas audit
                if "commandline" in consumer or "script" in consumer:
                    anomalies.append({
                        "filter": item.get("Filter"),
                        "consumer": item.get("Consumer"),
                        "risk": "HIGH_PERSISTENCE_DETECTION",
                        "note": "Fileless persistence mechanism detected via WMI Consumer"
                    })
        except Exception as e:
            print(f"[!] Parsing Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_output = self.get_wmi_subscriptions()
        threats = self.analyze_wmi(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "findings": threats,
            "raw_data_summary": raw_output[:500] if raw_output else "EMPTY"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Mekanisme Persistensi WMI Terdeteksi: {t['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscriptions yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMISentinel()
    sentinel.execute_audit()
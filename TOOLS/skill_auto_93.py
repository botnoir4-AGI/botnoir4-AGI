# auto_93
import subprocess
import json
import os
from datetime import datetime

class WMIPersistenceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Namespace root/subscription adalah lokasi utama persistensi WMI
        ps_script = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
        )
        try:
            cmd = f'powershell -ExecutionPolicy Bypass -Command "{ps_script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_WMI_QUERY: {str(e)}"

    def analyze_wmi_bindings(self, raw_json):
        anomalies = []
        if not raw_json or "ERROR" in raw_json:
            return anomalies

        try:
            data = json.loads(raw_json)
            # Normalisasi data (PowerShell mengembalikan dict jika hanya 1 entri)
            items = data if isinstance(data, list) else [data]
            
            for item in items:
                consumer = str(item.get("Consumer", "")).lower()
                # Heuristik: WMI binding yang menjalankan perintah shell atau skrip (ActiveScript/CommandLine)
                if any(kw in consumer for kw in ["commandline", "script", "powershell", "cmd.exe"]):
                    anomalies.append({
                        "filter": item.get("Filter"),
                        "consumer": item.get("Consumer"),
                        "risk": "HIGH_FILELESS_PERSISTENCE",
                        "details": "Potential unauthorized WMI event consumer detected."
                    })
        except Exception as e:
            print(f"[!] Parsing Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_output = self.get_wmi_subscriptions()
        threats = self.analyze_wmi_bindings(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "detected_threats": threats,
            "raw_log_summary": raw_output[:500] if raw_output else "EMPTY"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Terdeteksi Persistensi WMI: {t['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscription yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIPersistenceSentinel()
    sentinel.execute_audit()
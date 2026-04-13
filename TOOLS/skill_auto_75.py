# auto_75
import subprocess
import json
import os
from datetime import datetime

class WMISubscriptionSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_persistence_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk query FilterToConsumerBinding di namespace root/subscription
        ps_script = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
        )
        try:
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
            # Normalisasi data (jika hanya satu entri, PS mengembalikan dict bukan list)
            items = data if isinstance(data, list) else [data]
            
            for item in items:
                filter_ref = str(item.get("Filter", "")).lower()
                consumer_ref = str(item.get("Consumer", "")).lower()
                
                # Heuristik: Tandai binding yang bukan bagian dari standar OS (SCM, BDESVC, dll)
                # Seringkali malware menggunakan CommandLineEventConsumer atau ActiveScriptEventConsumer
                if "commandline" in consumer_ref or "script" in consumer_ref:
                    anomalies.append({
                        "filter": filter_ref,
                        "consumer": consumer_ref,
                        "risk": "HIGH_FILELESS_PERSISTENCE",
                        "impact": "Code execution via WMI Event"
                    })
        except Exception as e:
            print(f"[!] Parsing Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_data = self.get_wmi_subscriptions()
        threats = self.analyze_wmi(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "detected_threats": threats,
            "raw_count": len(threats) if threats else 0
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: WMI Persistence Terdeteksi: {t['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscriptions yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMISubscriptionSentinel()
    sentinel.execute_audit()
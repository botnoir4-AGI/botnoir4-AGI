# auto_71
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
        try:
            # Menggunakan PowerShell untuk menarik detail binding filter-ke-consumer di namespace root/subscription
            ps_script = (
                "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
                "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
            )
            cmd = f'powershell -Command "{ps_script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_wmi_data(self, raw_json):
        anomalies = []
        if not raw_json or "ERROR" in raw_json:
            return anomalies

        try:
            data = json.loads(raw_json)
            # Normalisasi data (jika hanya satu entri, PowerShell tidak mengembalikan list)
            if isinstance(data, dict):
                data = [data]
            
            for item in data:
                filter_path = str(item.get("Filter", "")).lower()
                consumer_path = str(item.get("Consumer", "")).lower()
                
                # Heuristik: Tandai consumer yang menjalankan CommandLine atau ActiveScript yang mencurigakan
                suspicious_patterns = ["commandline", "activescript", "powershell", "encodedcommand", "temp"]
                if any(p in consumer_path for p in suspicious_patterns):
                    anomalies.append({
                        "filter": filter_path,
                        "consumer": consumer_path,
                        "risk": "HIGH_PERSISTENCE_DETECTION",
                        "reason": "WMI Event Consumer with potential code execution capability detected."
                    })
        except Exception as e:
            print(f"[!] Parsing Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_output = self.get_wmi_subscriptions()
        threats = self.analyze_wmi_data(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "detected_anomalies": threats,
            "raw_count": len(threats) if threats else 0
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Persistence Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Mekanisme Persistensi WMI Terdeteksi: {t['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscriptions yang mencurigakan di namespace root/subscription.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIPersistenceSentinel()
    sentinel.execute_audit()
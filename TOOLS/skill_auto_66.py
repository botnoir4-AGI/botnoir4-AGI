# auto_66
import subprocess
import json
import os
from datetime import datetime

class WMIPersistenceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wmi_subscriptions(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PowerShell untuk menarik FilterToConsumerBinding di namespace root/subscription
            # Ini adalah indikator utama persistensi WMI
            ps_cmd = (
                "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
                "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
            )
            cmd = f'powershell -Command "{ps_cmd}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_WMI_QUERY: {str(e)}"

    def analyze_wmi_data(self, raw_data):
        anomalies = []
        if not raw_data or "ERROR" in raw_data:
            return anomalies

        try:
            data = json.loads(raw_data)
            # Normalisasi jika hanya satu entri (bukan list)
            if isinstance(data, dict):
                data = [data]
            
            for item in data:
                # Heuristik: WMI binding yang tidak dikelola oleh sistem standar
                # Biasanya mengandung script (ActiveScriptEventConsumer) atau command line (CommandLineEventConsumer)
                consumer = str(item.get("Consumer", "")).lower()
                if "commandline" in consumer or "script" in consumer:
                    anomalies.append({
                        "filter": item.get("Filter"),
                        "consumer": item.get("Consumer"),
                        "risk": "HIGH_PERSISTENCE_DETECTION"
                    })
        except Exception as e:
            print(f"[!] Parsing Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_output = self.get_wmi_subscriptions()
        threats = self.analyze_wmi_data(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "detected_anomalies": threats,
            "raw_log": raw_output[:500] # Cuplikan data mentah
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Persistence Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: WMI Persistence Terdeteksi: {t['consumer']}")
        else:
            print("[SAFE] Tidak ditemukan WMI Event Subscriptions yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIPersistenceSentinel()
    sentinel.execute_audit()
# auto_42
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

    def get_wmi_persistence(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PowerShell untuk mendeteksi binding WMI Event yang sering digunakan untuk backdoor
            # Fokus pada __EventFilter dan __EventConsumer
            cmd = 'powershell -Command "Get-WmiObject -Namespace root\subscription -Class __FilterToConsumerBinding"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=25, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_wmi_bindings(self, raw_output):
        anomalies = []
        # Mengabaikan entri standar jika ada, menandai entri yang tidak dikenal
        # Malware biasanya menggunakan nama filter seperti 'BotFilter', 'Updater', atau string acak
        if not raw_output or len(raw_output.strip()) == 0:
            return []

        lines = raw_output.strip().splitlines()
        for line in lines:
            if "Filter" in line or "Consumer" in line:
                # Heuristik: Setiap binding di namespace subscription perlu diawasi jika bukan default OS
                anomalies.append({
                    "raw_entry": line.strip(),
                    "timestamp": datetime.now().isoformat(),
                    "risk": "POTENTIAL_WMI_BACKDOOR"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_wmi_persistence()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit WMI: {raw_data}")
            return

        threats = self.analyze_wmi_bindings(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "detected_bindings": threats,
            "raw_summary": raw_data[:500] if raw_data else "No bindings found"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Repository Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Binding WMI mencurigakan terdeteksi: {t['raw_entry']}")
        else:
            print("[SAFE] Tidak ada persistensi WMI (FilterToConsumerBinding) yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log tersimpan di {self.log_file}")

if __name__ == "__main__":
    sentinel = WMIPersistenceSentinel()
    sentinel.execute_audit()
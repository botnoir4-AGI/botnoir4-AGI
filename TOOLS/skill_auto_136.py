# auto_136
import subprocess
import json
import os
from datetime import datetime

class WMIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wmi_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_wmi_persistence(self):
        print(f"[WMI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan PowerShell untuk menarik data binding WMI yang sering disalahgunakan
        ps_cmd = (
            "Get-WmiObject -Namespace root\\subscription -Class __FilterToConsumerBinding | "
            "Select-Object Filter, Consumer, CreatorSID | ConvertTo-Json"
        )
        
        try:
            process = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, timeout=30)
            if not process.stdout.strip():
                return []
            return json.loads(process.stdout)
        except Exception as e:
            print(f"[!] ERROR: Gagal mengakses WMI Repository: {e}")
            return None

    def execute_audit(self):
        findings = self.scan_wmi_persistence()
        status = "CRITICAL" if findings else "STABLE"
        
        # Heuristik: Filter consumer yang bukan default sistem
        suspicious_entries = []
        if findings:
            if isinstance(findings, dict): findings = [findings]
            for entry in findings:
                consumer = str(entry.get("Consumer", "")).lower()
                # Deteksi eksekusi script atau command line tersembunyi
                if "commandline" in consumer or "script" in consumer:
                    suspicious_entries.append(entry)

        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "ANOMALY_DETECTED" if suspicious_entries else "STABLE",
            "total_bindings": len(findings) if findings else 0,
            "suspicious_bindings": suspicious_entries
        }

        with open(self.log_file, "w") as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WMI Infrastructure: {report['status']}")
        if suspicious_entries:
            for item in suspicious_entries:
                print(f"[!] ALERT: WMI Persistence Terdeteksi: {item['Consumer']}")
        else:
            print("[SAFE] Tidak ditemukan fileless persistence pada WMI.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    auditor = WMIAuditor()
    auditor.execute_audit()
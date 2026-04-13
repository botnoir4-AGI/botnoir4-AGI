# auto_177
import os
import json
import winreg
import subprocess
from datetime import datetime

class CloudSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "cloud_sync_audit_v2.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_sync_mechanisms(self):
        print(f"[CLOUD_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Audit Registry Run Keys dengan penanganan tipe data eksplisit
        run_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_path) as key:
                i = 0
                while True:
                    try:
                        name, value, val_type = winreg.EnumValue(key, i)
                        if "onedrive" in name.lower():
                            val_str = str(value).lower()
                            if "temp" in val_str or "public" in val_str or not val_str.endswith("onedrive.exe"):
                                findings.append({
                                    "target": name,
                                    "path": val_str,
                                    "risk": "SUSPICIOUS_ONEDRIVE_STARTUP"
                                })
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Startup Audit Error: {e}")

        # 2. Audit OneDrive Mount Points via Command Line
        try:
            cmd = "powershell -Command \"Get-ChildItem -Path $env:OneDrive -ErrorAction SilentlyContinue | Select-Object Name, LinkType, Target\""
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                findings.append({
                    "target": "ONEDRIVE_MOUNT_POINTS",
                    "data": result.stdout[:500],
                    "status": "CHECK_FOR_JUNCTIONS"
                })
        except Exception as e:
            print(f"[!] Mount Audit Error: {e}")

        return findings

    def execute_audit(self):
        anomalies = self.audit_sync_mechanisms()
        status = "CRITICAL" if any(a.get("risk") for a in anomalies) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Cloud Sync Integrity & OneDrive Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Cloud Persistence Subsystem: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a.get('target')} -> {a.get('path') or 'Manual check required'}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada mekanisme sinkronisasi cloud.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = CloudSentinel()
    sentinel.execute_audit()
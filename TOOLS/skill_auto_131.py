# auto_131
import winreg
import json
import os
from datetime import datetime

class IFEOSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ifeo_audit_report.json")
        self.reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_ifeo(self):
        print(f"[IFEO_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as key:
                i = 0
                while True:
                    try:
                        image_name = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, image_name) as subkey:
                            try:
                                debugger, _ = winreg.QueryValueEx(subkey, "Debugger")
                                findings.append({
                                    "target_binary": image_name,
                                    "debugger_payload": debugger,
                                    "risk": "HIGH_PERSISTENCE_BACKDOOR"
                                })
                            except FileNotFoundError:
                                pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.scan_ifeo()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "audit_scope": "IFEO Debugger Hijacking"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Image Execution Subsystem: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Hijack Terdeteksi! Target: {a['target_binary']} -> Payload: {a['debugger_payload']}")
        else:
            print("[SAFE] Tidak ditemukan manipulasi 'Debugger' pada IFEO.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = IFEOSentinel()
    sentinel.execute_audit()
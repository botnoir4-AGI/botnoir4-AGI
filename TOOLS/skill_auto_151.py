# auto_151
import winreg
import json
import os
from datetime import datetime

class IFEOCoreAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ifeo_backdoor_audit.json")
        self.target_keys = ["sethc.exe", "utilman.exe", "osk.exe", "magnify.exe", "displayswitch.exe"]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_ifeo_backdoors(self):
        print(f"[IFEO_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        base_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options"

        for target in self.target_keys:
            full_path = f"{base_path}\\{target}"
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, full_path) as key:
                    try:
                        debugger_val, _ = winreg.QueryValueEx(key, "debugger")
                        findings.append({
                            "target": target,
                            "debugger_payload": debugger_val,
                            "risk": "CRITICAL_AUTH_BYPASS_BACKDOOR"
                        })
                    except FileNotFoundError:
                        continue
            except FileNotFoundError:
                continue
            except Exception as e:
                print(f"[!] Registry Access Error on {target}: {e}")
        
        return findings

    def execute_audit(self):
        anomalies = self.scan_ifeo_backdoors()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Accessibility Features Hijack Audit (IFEO)"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Logon Accessibility Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Backdoor Terdeteksi pada {a['target']} -> Payload: {a['debugger_payload']}")
        else:
            print("[SAFE] Tidak ditemukan manipulasi Debugger pada fitur aksesibilitas.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = IFEOCoreAuditor()
    sentinel.execute_audit()
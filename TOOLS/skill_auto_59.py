# auto_59
import winreg
import json
import os
from datetime import datetime

class COMHijackSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_hijack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_user_clsid(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            reg_path = r"Software\Classes\CLSID"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
                index = 0
                while True:
                    try:
                        subkey_name = winreg.EnumKey(key, index)
                        full_subkey_path = f"{reg_path}\\{subkey_name}\\InprocServer32"
                        try:
                            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, full_subkey_path) as subkey:
                                value, _ = winreg.QueryValueEx(subkey, "")
                                # Heuristik: Entri di HKCU yang menimpa system object di HKLM adalah red flag
                                findings.append({
                                    "clsid": subkey_name,
                                    "module_path": value,
                                    "timestamp": datetime.now().isoformat(),
                                    "risk": "SUSPICIOUS_USER_COM_OVERRIDE"
                                })
                        except FileNotFoundError:
                            pass
                        index += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Error: {str(e)}")
        return findings

    def execute_audit(self):
        hijack_points = self.scan_user_clsid()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if hijack_points else "STABLE",
            "detected_hijacks": hijack_points,
            "total_count": len(hijack_points)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Object Integrity: {report['status']}")
        if hijack_points:
            for h in hijack_points:
                print(f"[!] ALERT: Potensi COM Hijack terdeteksi: {h['clsid']} -> {h['module_path']}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada entri CLSID User-level.")

        print(f"[AUDIT_COMPLETE] Log tersimpan: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMHijackSentinel()
    sentinel.execute_audit()
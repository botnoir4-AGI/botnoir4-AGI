# auto_148
import winreg
import json
import os
from datetime import datetime

class COMHijackAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_hijack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_clsid_overrides(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        hkcu_clsid_path = r"Software\Classes\CLSID"
        
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, hkcu_clsid_path) as root_key:
                i = 0
                while True:
                    try:
                        clsid = winreg.EnumKey(root_key, i)
                        try:
                            # Cek keberadaan InprocServer32 yang sering digunakan untuk hijack
                            target_path = rf"{hkcu_clsid_path}\{clsid}\InprocServer32"
                            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, target_path) as subkey:
                                dll_path, _ = winreg.QueryValueEx(subkey, "")
                                
                                # Heuristik: DLL di folder user (AppData/Temp/Downloads) adalah anomali berat
                                dll_lower = dll_path.lower()
                                if any(x in dll_lower for x in ["appdata", "temp", "users\\public", "downloads"]):
                                    findings.append({
                                        "clsid": clsid,
                                        "payload_path": dll_path,
                                        "risk": "HIGH_POTENTIAL_COM_HIJACK"
                                    })
                        except FileNotFoundError:
                            pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_clsid_overrides()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "total_inspected": "HKCU_CLSID_Scope"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Object Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Hijack Terdeteksi! CLSID: {a['clsid']} -> DLL: {a['payload_path']}")
        else:
            print("[SAFE] Tidak ditemukan override CLSID mencurigakan pada HKCU.")

        print(f"[AUDIT_COMPLETE] Report saved to: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMHijackAuditor()
    sentinel.execute_audit()
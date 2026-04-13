# auto_142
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

    def scan_user_clsids(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        path = r"Software\Classes\CLSID"
        
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as clsid_key:
                i = 0
                while True:
                    try:
                        guid = winreg.EnumKey(clsid_key, i)
                        # Cek InprocServer32 untuk pemuatan DLL
                        try:
                            server_path = rf"{path}\{guid}\InprocServer32"
                            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, server_path) as s_key:
                                dll_path, _ = winreg.QueryValueEx(s_key, "")
                                # Heuristik: Tandai jika DLL berada di folder profil user (AppData/Temp)
                                if any(x in dll_path.lower() for x in ["appdata", "temp", "users\\public"]):
                                    findings.append({
                                        "guid": guid,
                                        "dll_path": dll_path,
                                        "risk": "SUSPICIOUS_USER_COM_OBJECT"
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
        anomalies = self.scan_user_clsids()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "User-level COM Infrastructure Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi Potensi COM Hijack! GUID: {a['guid']} | DLL: {a['dll_path']}")
        else:
            print("[SAFE] Tidak ditemukan override CLSID mencurigakan di HKCU.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMHijackAuditor()
    sentinel.execute_audit()
# auto_126
import winreg
import json
import os
from datetime import datetime

class COMSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_hijack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_user_clsid(self):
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
                            with winreg.OpenKey(clsid_key, rf"{guid}\InprocServer32") as server_key:
                                dll_path, _ = winreg.QueryValueEx(server_key, "")
                                # Heuristik: Tandai jika DLL berada di AppData atau jalur non-standar
                                if any(x in dll_path.lower() for x in ["appdata", "temp", "users\\public"]):
                                    findings.append({
                                        "guid": guid,
                                        "dll": dll_path,
                                        "risk": "SUSPICIOUS_USER_COM_OBJECT"
                                    })
                        except FileNotFoundError:
                            pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.scan_user_clsid()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "User-level COM Object Persistence Audit"
        }

        with open(self.log_file, "w") as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Infrastructure Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: COM Hijack Terdeteksi! GUID: {a['guid']} | Path: {a['dll']}")
        else:
            print("[SAFE] Tidak ditemukan override CLSID mencurigakan di HKCU.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMSentinel()
    sentinel.execute_audit()
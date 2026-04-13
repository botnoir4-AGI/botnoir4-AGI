# auto_137
import winreg
import json
import os
from datetime import datetime

class COMIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_hijack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_clsid_hijacks(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        hijacks = []
        user_clsid_path = r"Software\Classes\CLSID"
        
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, user_clsid_path) as root_key:
                info = winreg.QueryInfoKey(root_key)
                for i in range(info[0]):
                    clsid = winreg.EnumKey(root_key, i)
                    try:
                        # Cek keberadaan InprocServer32 di HKCU (Redflag utama hijack)
                        with winreg.OpenKey(root_key, f"{clsid}\\InprocServer32") as subkey:
                            dll_path, _ = winreg.QueryValueEx(subkey, "")
                            # Heuristik: Jika DLL berada di AppData atau Temp
                            dll_lower = dll_path.lower()
                            if "appdata" in dll_lower or "temp" in dll_lower or "users" in dll_lower:
                                hijacks.append({
                                    "clsid": clsid,
                                    "dll_path": dll_path,
                                    "risk": "HIGH_POTENTIAL_COM_HIJACK"
                                })
                    except FileNotFoundError:
                        continue
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return hijacks

    def execute_audit(self):
        anomalies = self.scan_clsid_hijacks()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "audit_target": "COM Object Hijacking (HKCU Override)"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Infrastructure: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Hijack Terdeteksi! CLSID: {a['clsid']} -> Path: {a['dll_path']}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada pemuatan objek COM tingkat pengguna.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMIntegrityAuditor()
    sentinel.execute_audit()
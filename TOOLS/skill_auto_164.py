# auto_164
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

    def scan_com_hijacks(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        hkcu_clsid_path = r"Software\Classes\CLSID"
        
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, hkcu_clsid_path) as clsid_key:
                idx = 0
                while True:
                    try:
                        guid = winreg.EnumKey(clsid_key, idx)
                        inproc_path = f"{hkcu_clsid_path}\\{guid}\\InprocServer32"
                        try:
                            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, inproc_path) as server_key:
                                dll_path, _ = winreg.QueryValueEx(server_key, "")
                                # Heuristik: CLSID di HKCU seringkali merupakan indikator hijacking jika mengarah ke biner
                                findings.append({
                                    "guid": guid,
                                    "dll_payload": str(dll_path),
                                    "risk": "POTENTIAL_COM_HIJACK"
                                })
                        except FileNotFoundError:
                            pass
                        idx += 1
                    except OSError:
                        break
        except FileNotFoundError:
            print("[!] HKCU CLSID key not found.")
        except Exception as e:
            print(f"[!] Audit Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_com_hijacks()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "COM Object Hijacking & Registry Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Subsystem Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi User-Level COM Override: {a['guid']} -> {a['dll_payload']}")
        else:
            print("[SAFE] Tidak ditemukan anomali COM Hijacking pada registri user.")

        print(f"[AUDIT_COMPLETE] Report saved at: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMIntegrityAuditor()
    sentinel.execute_audit()
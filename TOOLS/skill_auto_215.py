# auto_215
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_COMSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "com_hijack_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_com_hijacks(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Logika Kasualitas: Memeriksa InprocServer32 di HKCU yang mendahului HKLM
        # Ini adalah teknik umum untuk persistensi tanpa hak akses admin.
        try:
            hkcu_clsid = r"Software\Classes\CLSID"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, hkcu_clsid) as clsid_key:
                for i in range(winreg.QueryInfoKey(clsid_key)[0]):
                    guid = winreg.EnumKey(clsid_key, i)
                    try:
                        server_path = f"{hkcu_clsid}\\{guid}\\InprocServer32"
                        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, server_path) as server_key:
                            dll_path, _ = winreg.QueryValueEx(server_key, "")
                            findings.append({
                                "guid": guid,
                                "dll": dll_path,
                                "type": "InprocServer32"
                            })
                    except WindowsError:
                        continue
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        hijacks = self.scan_com_hijacks()
        
        # Logika Finalitas: Kedaulatan registri aplikasi tidak boleh dialihkan ke binary tidak dikenal
        status = "STABLE"
        anomalies = []
        
        trusted_roots = ["C:\\Windows\\System32", "C:\\Program Files"]

        for h in hijacks:
            dll = h['dll'].lower()
            # Anomali: DLL di folder user (Temp/Roaming) yang dimuat sebagai objek COM
            if any(x in dll for x in ["temp", "appdata", "users\\public"]):
                status = "CRITICAL"
                anomalies.append(f"COM_HIJACK_DETECTED: GUID {h['guid']} mengarah ke {dll}")
            
            # Cek apakah file benar-benar ada
            if not os.path.exists(h['dll'].strip('"')):
                anomalies.append(f"GHOST_COM_REFERENCE: {h['guid']} merujuk pada file yang hilang.")

        report = {
            "cycle": 215,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_user_com_objects": len(hijacks),
            "anomalies": anomalies,
            "meta": "COM Hijacking & User-Level Persistence Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan upaya pembajakan objek COM di level user.")

        print(f"[AUDIT_COMPLETE] Log archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_COMSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 215 Selesai. Kedaulatan objek sistem terproteksi.")
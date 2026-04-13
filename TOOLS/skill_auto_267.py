# auto_267
import os
import json
import winreg
import subprocess
from datetime import datetime

class UMBRA_Object_Persistence_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "object_persistence_audit_v267.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_com_hijacking(self):
        # Memeriksa entri CLSID di InprocServer32 yang merujuk ke lokasi tidak lazim
        # Logika: COM Hijacking memintas kedaulatan eksekusi aplikasi legal.
        suspicious_clsids = []
        path = r"Software\Classes\CLSID"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        clsid_name = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, f"{clsid_name}\\InprocServer32") as subkey:
                            value, _ = winreg.QueryValueEx(subkey, "")
                            if any(p in value.lower() for p in ["temp", "appdata", "public"]):
                                suspicious_clsids.append({"clsid": clsid_name, "path": value})
                    except:
                        continue
        except:
            pass
        return suspicious_clsids

    def audit_wmi_event_filters(self):
        # Mendeteksi WMI Event Filters yang mencurigakan (digunakan untuk persistensi)
        wmi_findings = []
        try:
            cmd = "wmic /namespace:\\\\root\\subscription PATH __EventFilter get Name, Query /format:csv"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            wmi_findings = res.stdout.splitlines()
        except:
            pass
        return wmi_findings

    def execute_evolution(self):
        print(f"[UMBRA_OBJECT_AUDIT] Memulai Siklus 267: Audit Persistensi COM & WMI.")
        
        com_hijacks = self.audit_com_hijacking()
        wmi_events = self.audit_wmi_event_filters()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Objek sistem yang dibajak merusak integritas seluruh rantai eksekusi.
        if com_hijacks:
            status = "CRITICAL"
            for c in com_hijacks:
                anomalies.append(f"COM_HIJACK_DETECTED: {c['clsid']} -> {c['path']}")

        if len(wmi_events) > 1: # Header + Default content
            status = "CAUTION"
            anomalies.append(f"WMI_EVENT_SUBSCRIPTION_ACTIVE: Potential persistence detected.")

        report = {
            "cycle": 267,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "persistence_state": {
                "com_hijacking_count": len(com_hijacks),
                "wmi_event_filters": wmi_events
            },
            "meta": "COM Object Hijacking & WMI Persistence Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Object Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan pembajakan objek COM atau filter WMI yang mencurigakan.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 267 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Object_Persistence_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 267 Selesai. Integritas objek sistem diverifikasi.")
# auto_214
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_RDPSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "rdp_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_rdp_registry(self):
        print(f"[RDP_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Cek fDenyTSConnections (RDP Status)
        # 2. Cek UserAuthentication (NLA Status)
        # 3. Cek Shadowing Policy (Potensi pemantauan diam-diam)
        reg_paths = {
            "RDP_Enabled": (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Terminal Server", "fDenyTSConnections"),
            "NLA_Required": (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp", "UserAuthentication"),
            "Shadow_Policy": (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services", "Shadow")
        }

        for key, (hive, path, value_name) in reg_paths.items():
            try:
                with winreg.OpenKey(hive, path) as reg_key:
                    val, _ = winreg.QueryValueEx(reg_key, value_name)
                    findings[key] = val
            except WindowsError:
                findings[key] = "NOT_SET"
        
        return findings

    def check_active_sessions(self):
        # 4. Deteksi sesi aktif yang mencurigakan (query user)
        sessions = []
        try:
            result = subprocess.run(["query", "user"], capture_output=True, text=True, shell=True)
            if result.stdout:
                sessions = result.stdout.splitlines()
        except:
            pass
        return sessions

    def execute_audit(self):
        rdp_data = self.audit_rdp_registry()
        active_sessions = self.check_active_sessions()
        
        # Logika Kasualitas: RDP Aktif + NLA Mati + Shadowing Tanpa Izin = Jalur Eksfiltrasi Sempurna
        status = "STABLE"
        anomalies = []

        if rdp_data.get("RDP_Enabled") == 0: # 0 berarti Enabled pada fDenyTSConnections
            status = "CAUTION"
            anomalies.append("RDP_SERVICE_ACTIVE: Remote access is enabled.")
            
            if rdp_data.get("NLA_Required") == 0:
                status = "CRITICAL"
                anomalies.append("NLA_DISABLED: System vulnerable to BlueKeep/pre-auth attacks.")

        if rdp_data.get("Shadow_Policy") in [1, 2, 3, 4]:
            anomalies.append(f"RDP_SHADOWING_CONFIGURED: Level {rdp_data['Shadow_Policy']} (Potential monitoring).")

        report = {
            "cycle": 214,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_rdp": rdp_data,
            "active_users": active_sessions,
            "meta": "RDP Access & Shadowing Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Remote Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Konfigurasi RDP aman dan sesuai protokol kedaulatan.")

        print(f"[AUDIT_COMPLETE] Report cached: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_RDPSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 214 Selesai. Gerbang akses jarak jauh dalam pemantauan.")
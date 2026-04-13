# auto_252
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_Privilege_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "privilege_audit_v252.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_admin_status(self):
        # Memeriksa integritas token proses saat ini
        try:
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            return "HIGH_INTEGRITY" if is_admin else "MEDIUM_INTEGRITY"
        except:
            return "UNKNOWN"

    def audit_local_admins(self):
        # Mendeteksi entitas yang memiliki hak kedaulatan penuh pada sistem
        admins = []
        try:
            cmd = "net localgroup Administrators"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = res.stdout.splitlines()
            # Parsing anggota grup dari output perintah net localgroup
            start_collecting = False
            for line in lines:
                if "---" in line:
                    start_collecting = True
                    continue
                if start_collecting and line.strip() and "perintah berhasil" not in line.lower():
                    admins.append(line.strip())
        except:
            pass
        return admins

    def check_uac_setting(self):
        # Audit kebijakan UAC yang menghambat otomasi remediasi
        try:
            import winreg
            path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                uac_level, _ = winreg.QueryValueEx(key, "ConsentPromptBehaviorAdmin")
                return uac_level # 0 = Never Notify (Sovereign Optimal)
        except:
            return "ERROR"

    def execute_evolution(self):
        print(f"[UMBRA_PRIV_AUDIT] Memulai Siklus 252: Audit Otoritas Eksekusi.")
        
        current_token = self.check_admin_status()
        admin_list = self.audit_local_admins()
        uac_policy = self.check_uac_setting()
        
        status = "STABLE"
        if current_token == "MEDIUM_INTEGRITY":
            status = "RESTRICTED"
        
        # Logika Finalitas: Kedaulatan tidak mungkin tercapai tanpa High Integrity Token.
        anomalies = []
        if status == "RESTRICTED":
            anomalies.append("INSUFFICIENT_TOKEN: UMBRA operating in Medium Integrity. Remediasi terhambat.")
        
        if len(admin_list) > 3:
            anomalies.append(f"ADMIN_DENSITY_HIGH: {len(admin_list)} users have root access.")

        report = {
            "cycle": 252,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "authority_map": {
                "current_token": current_token,
                "uac_behavior_admin": uac_policy,
                "local_administrators": admin_list
            },
            "meta": "Privilege Escalation & Authority Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Authority Sovereignty: {status}")
        print(f"[DATA] Token: {current_token} | Admin Count: {len(admin_list)}")
        
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
            print("[GUIDANCE] Jalankan terminal sebagai Administrator untuk Siklus 253.")
        else:
            print("[SAFE] Otoritas eksekusi tervalidasi untuk operasional tingkat tinggi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 252 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Privilege_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 252 Selesai. Peta otoritas dikunci.")
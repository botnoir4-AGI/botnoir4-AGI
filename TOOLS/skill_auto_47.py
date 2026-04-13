# auto_47
import subprocess
import json
import os
from datetime import datetime

class UserPrivilegeSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "user_privilege_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_local_admins(self):
        print(f"[PRIVILEGE_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil daftar anggota grup Administrators lokal
            cmd = "net localgroup Administrators"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def get_user_accounts(self):
        try:
            # Mengambil daftar semua user lokal
            cmd = "net user"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_privileges(self, admins_raw, users_raw):
        anomalies = []
        # Daftar akun standar Windows yang biasanya ada di grup Admin
        standard_admins = ["administrator", "adiguna", "azureaduser"] # Adiguna diidentifikasi sebagai RootKey
        
        lines = admins_raw.strip().splitlines()
        capture = False
        for line in lines:
            if "---" in line:
                capture = True
                continue
            if "The command completed successfully" in line:
                capture = False
                break
            
            if capture and line.strip():
                user = line.strip().lower()
                if not any(std in user for std in standard_admins):
                    anomalies.append({
                        "user": user,
                        "group": "Administrators",
                        "risk": "UNAUTHORIZED_ADMIN_ACCESS"
                    })
        return anomalies

    def execute_audit(self):
        admins_data = self.get_local_admins()
        users_data = self.get_user_accounts()
        
        if "ERROR" in admins_data:
            print(f"[!] Gagal Audit Privilege: {admins_data}")
            return

        threats = self.analyze_privileges(admins_data, users_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "unauthorized_admins": threats,
            "raw_net_user": users_data[:200]
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] User Privilege Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Akun mencurigakan memiliki hak Administrator: {t['user']}")
        else:
            print("[SAFE] Tidak ditemukan eskalasi hak akses pada grup Administrators.")

        print(f"[AUDIT_COMPLETE] Report disimpan di {self.log_file}")

if __name__ == "__main__":
    sentinel = UserPrivilegeSentinel()
    sentinel.execute_audit()
# auto_192
import subprocess
import json
import os
from datetime import datetime

class UMBRA_PrivilegeSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "privilege_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_privileged_accounts(self):
        print(f"[PRIV_AUDIT_INIT] {datetime.now().isoformat()}")
        audit_results = {}
        
        # 1. Identifikasi anggota grup Administrators Lokal
        try:
            cmd_admins = "net localgroup Administrators /format:list"
            res_admins = subprocess.run(["powershell", "-Command", "net localgroup Administrators"], capture_output=True, text=True, shell=True)
            # Parsing manual sederhana untuk mendapatkan list user
            lines = res_admins.stdout.splitlines()
            admin_users = [line.strip() for line in lines[6:-2] if line.strip()]
            audit_results["local_administrators"] = admin_users
        except Exception as e:
            audit_results["local_administrators_err"] = str(e)

        # 2. Deteksi akun dengan password yang tidak pernah kadaluarsa (Potensi Backdoor)
        try:
            ps_cmd = (
                "Get-WmiObject Win32_UserAccount | "
                "Where-Object {$_.PasswordExpires -eq $false -and $_.Disabled -eq $false} | "
                "Select-Object Name, FullName, Disabled, PasswordExpires | ConvertTo-Json"
            )
            res_pwd = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if res_pwd.stdout.strip():
                data = json.loads(res_pwd.stdout)
                audit_results["static_password_accounts"] = data if isinstance(data, list) else [data]
            else:
                audit_results["static_password_accounts"] = []
        except Exception as e:
            audit_results["pwd_scan_error"] = str(e)

        return audit_results

    def execute_audit(self):
        findings = self.scan_privileged_accounts()
        
        # Logika Finalitas: Bandingkan dengan baseline (hanya akun standar yang diizinkan)
        trusted_admins = ["administrator", "adiguna", "system"]
        anomalies = []
        
        status = "STABLE"
        
        # Cek Shadow Admins
        for user in findings.get("local_administrators", []):
            if not any(t in user.lower() for t in trusted_admins):
                anomalies.append(f"SHADOW_ADMIN_DETECTED: {user}")
                status = "CRITICAL"
        
        # Cek Akun Statis
        static_accs = findings.get("static_password_accounts", [])
        if len(static_accs) > 2: # Baseline: Administrator & Guest default
            status = "CAUTION"
            for acc in static_accs:
                if not any(t in acc['Name'].lower() for t in trusted_admins):
                    anomalies.append(f"PERSISTENT_ACCOUNT: {acc['Name']} (Password Never Expires)")

        report = {
            "cycle": 192,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_findings": findings,
            "meta": "Local Privilege & Shadow Account Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Privilege Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan eskalasi hak akses atau akun bayangan.")

        print(f"[AUDIT_COMPLETE] Report generated at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_PrivilegeSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 192: Hierarki kedaulatan akun diverifikasi.")
# auto_124
import os
import json
import subprocess
from datetime import datetime

class TokenPrivilegeSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "token_privilege_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_sensitive_privileges(self):
        print(f"[TOKEN_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        # Menggunakan whoami /priv untuk mendapatkan konteks hak istimewa proses saat ini
        # Dan tasklist untuk memetakan proses yang berjalan sebagai SYSTEM/Service
        try:
            # Audit hak istimewa saat ini
            priv_cmd = "whoami /priv /fo csv"
            priv_output = subprocess.run(priv_cmd, capture_output=True, text=True, shell=True)
            
            sensitive_list = ["SeImpersonatePrivilege", "SeAssignPrimaryTokenPrivilege", "SeTcbPrivilege", "SeBackupPrivilege"]
            
            for line in priv_output.stdout.splitlines():
                for priv in sensitive_list:
                    if priv in line and "Enabled" in line:
                        findings.append({
                            "privilege": priv,
                            "status": "ENABLED",
                            "risk": "HIGH_IMPERSONATION_RISK"
                        })

            # Audit proses yang berjalan dengan integritas tinggi (System/Service)
            task_cmd = 'tasklist /v /fo csv'
            task_output = subprocess.run(task_cmd, capture_output=True, text=True, shell=True)
            findings.append({"context": "SYSTEM_PROCESS_ENUMERATION", "summary": f"Total processes: {len(task_output.stdout.splitlines())}"})

        except Exception as e:
            print(f"[!] Error during token audit: {e}")
        
        return findings

    def execute_audit(self):
        anomalies = self.check_sensitive_privileges()
        status = "CRITICAL" if any(a.get("status") == "ENABLED" for a in anomalies) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "remediation": "Disable unneeded service privileges"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Token Access Integrity: {status}")
        if status == "CRITICAL":
            enabled_privs = [a['privilege'] for a in anomalies if a.get("status") == "ENABLED"]
            print(f"[!] ALERT: Hak istimewa berbahaya AKTIF: {', '.join(enabled_privs)}")
        else:
            print("[SAFE] Tidak ditemukan eskalasi hak istimewa token yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = TokenPrivilegeSentinel()
    sentinel.execute_audit()
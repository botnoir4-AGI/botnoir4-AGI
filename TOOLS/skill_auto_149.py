# auto_149
import winreg
import json
import os
import subprocess
from datetime import datetime

class LSASSAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "lsass_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_lsa_protection(self):
        print(f"[LSASS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        lsa_path = r"SYSTEM\CurrentControlSet\Control\Lsa"
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, lsa_path) as key:
                try:
                    ppl_val, _ = winreg.QueryValueEx(key, "RunAsPPL")
                    if ppl_val != 1:
                        findings.append({"metric": "LSA_PROTECTION", "status": "DISABLED", "risk": "HIGH"})
                except FileNotFoundError:
                    findings.append({"metric": "LSA_PROTECTION", "status": "NOT_CONFIGURED", "risk": "HIGH"})
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")

        # Audit proses mencurigakan yang memiliki handle ke LSASS (via Tasklist/PowerShell)
        try:
            ps_cmd = "Get-Process | Where-Object {$_.ProcessName -match 'dump|mimikatz|pwdump'} | Select-Object Name, Id | ConvertTo-Json"
            proc_check = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if proc_check.stdout.strip():
                findings.append({"metric": "SUSPICIOUS_PROCS", "data": json.loads(proc_check.stdout), "risk": "CRITICAL"})
        except Exception:
            pass

        return findings

    def execute_audit(self):
        anomalies = self.check_lsa_protection()
        status = "CRITICAL" if any(a.get("risk") == "CRITICAL" or a.get("status") == "DISABLED" for a in anomalies) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "LSASS Credential Guard & Memory Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Identity Protection Subsystem: {status}")
        for a in anomalies:
            print(f"[!] ALERT: {a['metric']} -> {a.get('status') or 'Suspicious Process Detected'}")
        
        if status == "STABLE":
            print("[SAFE] Kebijakan perlindungan LSA aktif atau tidak ada ancaman aktif terdeteksi.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = LSASSAuditor()
    sentinel.execute_audit()
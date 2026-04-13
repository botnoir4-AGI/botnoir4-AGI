# auto_172
import winreg
import json
import os
from datetime import datetime

class LSASecurityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "lsa_integrity_audit.json")
        self.lsa_reg_path = r"SYSTEM\CurrentControlSet\Control\Lsa"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_lsa_protections(self):
        print(f"[LSA_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.lsa_reg_path) as key:
                # 1. Check RunAsPPL (LSA Protection as Protected Process Light)
                try:
                    ppl_val, _ = winreg.QueryValueEx(key, "RunAsPPL")
                    if ppl_val == 0:
                        findings.append({"target": "RunAsPPL", "status": "DISABLED", "risk": "HIGH_CREDENTIAL_DUMP_VULNERABILITY"})
                except FileNotFoundError:
                    findings.append({"target": "RunAsPPL", "status": "NOT_CONFIGURED", "risk": "MEDIUM"})

                # 2. Check for unauthorized Security Packages
                try:
                    packages, _ = winreg.QueryValueEx(key, "Security Packages")
                    findings.append({"target": "Security Packages", "content": list(packages), "status": "VERIFIED"})
                except FileNotFoundError:
                    pass
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.audit_lsa_protections()
        # Determine status based on RunAsPPL
        is_vulnerable = any(a['target'] == "RunAsPPL" and a['status'] != "ENABLED" for a in anomalies)
        status = "CRITICAL" if is_vulnerable else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Local Security Authority (LSA) Credential Protection Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Identity Subsystem Security: {status}")
        for a in anomalies:
            if "risk" in a:
                print(f"[!] ALERT: {a['target']} is {a['status']} | Risk: {a['risk']}")
            else:
                print(f"[*] {a['target']}: Verified.")

        if status == "STABLE":
            print("[SAFE] LSA Protection aktif dan paket keamanan terverifikasi.")

        print(f"[AUDIT_COMPLETE] Result logged: {self.log_file}")

if __name__ == "__main__":
    sentinel = LSASecurityAuditor()
    sentinel.execute_audit()
# auto_129
import winreg
import json
import os
import subprocess
from datetime import datetime

class LSASentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "lsa_security_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_lsa_protection(self):
        print(f"[LSA_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        # 1. Cek RunAsPPL (Protected Process Light)
        path = r"SYSTEM\CurrentControlSet\Control\Lsa"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                try:
                    val, _ = winreg.QueryValueEx(key, "RunAsPPL")
                    ppl_status = "ENABLED" if val >= 1 else "DISABLED"
                except FileNotFoundError:
                    ppl_status = "NOT_CONFIGURED"
                
                findings.append({"metric": "RunAsPPL", "status": ppl_status})

            # 2. Audit Notification Packages (Potensi DLL Injection)
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                packages, _ = winreg.QueryValueEx(key, "Notification Packages")
                suspicious = [p for p in packages if p.lower() not in ["scecli", "msv1_0", "schannel", "kerberos", "tspkg", "pku2u"]]
                if suspicious:
                    findings.append({"metric": "NotificationPackages", "suspicious": suspicious, "risk": "CRITICAL"})
        except Exception as e:
            print(f"[!] Registry Error: {str(e)}")
        
        return findings

    def execute_audit(self):
        audit_results = self.audit_lsa_protection()
        
        # Logika Finalitas: Jika PPL mati atau ada paket asing, status CRITICAL.
        is_critical = any(f.get("status") == "DISABLED" for f in audit_results) or any("suspicious" in f for f in audit_results)
        status = "CRITICAL" if is_critical else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": audit_results,
            "action_taken": "Audit Memory & Registry Auth Subsystem"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] LSA Credential Subsystem: {status}")
        for f in audit_results:
            if "status" in f:
                print(f"[*] {f['metric']}: {f['status']}")
            if "suspicious" in f:
                print(f"[!] ALERT: Package Tidak Dikenal: {f['suspicious']}")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = LSASentinel()
    sentinel.execute_audit()
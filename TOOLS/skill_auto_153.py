# auto_153
import winreg
import json
import os
from datetime import datetime

class LSASSPAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "lsa_ssp_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_ssp_packages(self):
        print(f"[SSP_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        lsa_reg_path = r"System\CurrentControlSet\Control\Lsa"
        
        # Security Packages standar Microsoft
        known_good = ["kerberos", "msv1_0", "schannel", "wdigest", "tspkg", "pku2u", "livessp", "cloud ssp"]
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, lsa_reg_path) as key:
                # 1. Audit Security Packages (Multi-String)
                try:
                    packages, _ = winreg.QueryValueEx(key, "Security Packages")
                    for pkg in packages:
                        if pkg.lower() not in known_good:
                            findings.append({
                                "type": "UNRECOGNIZED_SSP_PACKAGE",
                                "name": pkg,
                                "risk": "CRITICAL_CREDENTIAL_THEFT_BACKDOOR"
                            })
                except FileNotFoundError:
                    print("[!] Value 'Security Packages' not found.")

                # 2. Audit Notification Packages
                try:
                    notifications, _ = winreg.QueryValueEx(key, "Notification Packages")
                    for n_pkg in notifications:
                        if n_pkg.lower() not in ["scecli", "rassfm"]:
                            findings.append({
                                "type": "CUSTOM_NOTIFICATION_PACKAGE",
                                "name": n_pkg,
                                "risk": "POTENTIAL_PASSWORD_FILTER_EXFIL"
                            })
                except FileNotFoundError:
                    pass

        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_ssp_packages()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "target": "Local Security Authority (LSA) Providers"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] LSA Security Provider Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Provider Tidak Dikenal: {a['name']} | Risk: {a['risk']}")
        else:
            print("[SAFE] Tidak ditemukan SSP atau Notification Package yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Result logged at: {self.log_file}")

if __name__ == "__main__":
    auditor = LSASSPAuditor()
    auditor.execute_audit()
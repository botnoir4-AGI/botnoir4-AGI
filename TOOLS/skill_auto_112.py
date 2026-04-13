# auto_112
import winreg
import json
import os
from datetime import datetime

class LSASecuritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "lsa_integrity_audit.json")
        self.lsa_path = r"SYSTEM\CurrentControlSet\Control\Lsa"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_security_packages(self):
        print(f"[LSA_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.lsa_path) as key:
                # Audit 'Security Packages' (SSP)
                try:
                    packages, _ = winreg.QueryValueEx(key, "Security Packages")
                    # Standar Windows SSP: kerberos, msv1_0, schannel, wdigest, tspkg, pku2u
                    trusted = ["kerberos", "msv1_0", "schannel", "wdigest", "tspkg", "pku2u", "livessp", "cloudap"]
                    for pkg in packages:
                        if pkg.lower() not in trusted:
                            findings.append({
                                "type": "UNTRUSTED_SSP_PACKAGE",
                                "name": pkg,
                                "risk": "CRITICAL_CREDENTIAL_THEFT_RISK"
                            })
                except FileNotFoundError:
                    pass

                # Audit 'Authentication Packages'
                try:
                    auth_pkgs, _ = winreg.QueryValueEx(key, "Authentication Packages")
                    for pkg in auth_pkgs:
                        if pkg.lower() not in ["msv1_0"]:
                            findings.append({
                                "type": "NON_STANDARD_AUTH_PACKAGE",
                                "name": pkg,
                                "risk": "HIGH_PERSISTENCE_RISK"
                            })
                except FileNotFoundError:
                    pass
        except Exception as e:
            print(f"[!] Registry Access Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.audit_security_packages()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "system_impact": "LSASS / Authentication Subsystem"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] LSA Protection Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi Package LSA Mencurigakan: {a['name']} ({a['type']})")
        else:
            print("[SAFE] Konfigurasi LSA Security Packages sesuai standar Windows.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = LSASecuritySentinel()
    sentinel.execute_audit()
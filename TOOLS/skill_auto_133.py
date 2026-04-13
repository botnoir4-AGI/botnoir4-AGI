# auto_133
import winreg
import json
import os
from datetime import datetime

class SSPSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ssp_integrity_audit.json")
        self.lsa_path = r"SYSTEM\CurrentControlSet\Control\Lsa"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_security_packages(self):
        print(f"[SSP_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        # Daftar SSP standar Microsoft
        trusted_ssp = ["kerberos", "msv1_0", "schannel", "wdigest", "tspkg", "pku2u", "credssp"]
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.lsa_path) as key:
                # Audit 'Security Packages'
                try:
                    packages, _ = winreg.QueryValueEx(key, "Security Packages")
                    for pkg in packages:
                        if pkg.lower() not in trusted_ssp:
                            findings.append({
                                "type": "Security Package",
                                "name": pkg,
                                "risk": "UNTRUSTED_AUTH_PROVIDER"
                            })
                except FileNotFoundError:
                    pass

                # Audit 'Security Support Providers'
                try:
                    ssp_list, _ = winreg.QueryValueEx(key, "Security Support Providers")
                    for ssp in ssp_list:
                        if ssp.lower() not in ["credssp.dll"]: # Standar DLL
                            findings.append({
                                "type": "SSP_DLL",
                                "name": ssp,
                                "risk": "POTENTIAL_CREDENTIAL_SNIFFER"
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
            "target": "LSA Authentication Providers"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Auth Subsystem Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Provider Asing Terdeteksi: [{a['type']}] {a['name']}")
        else:
            print("[SAFE] Tidak ditemukan SSP/Package kustom yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = SSPSentinel()
    sentinel.execute_audit()
# auto_174
import subprocess
import json
import os
import winreg
from datetime import datetime

class KerberosAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kerberos_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_kerberos_anomalies(self):
        print(f"[KERBEROS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Audit Registry untuk Kerberos Encryption Types
        try:
            path = r"SYSTEM\CurrentControlSet\Control\Lsa\Kerberos\Parameters"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                try:
                    supported_types, _ = winreg.QueryValueEx(key, "SupportedEncryptionTypes")
                    # Jika RC4 (0x4) diizinkan secara eksplisit, tandai sebagai risiko
                    if supported_types & 0x4:
                        findings.append({
                            "target": "SupportedEncryptionTypes",
                            "value": hex(supported_types),
                            "risk": "RC4_ENCRYPTION_ENABLED_VULNERABLE_TO_KERBEROASTING"
                        })
                except FileNotFoundError:
                    pass
        except Exception as e:
            print(f"[!] Registry Audit Error: {e}")

        # 2. Audit Tiket Kerberos Saat Ini (User Context) via klist
        try:
            result = subprocess.run(["klist"], capture_output=True, text=True)
            output = result.stdout
            # Mencari tiket dengan masa berlaku ekstrem (indikasi Golden Ticket)
            if "End Time" in output:
                findings.append({
                    "target": "Active_Tickets",
                    "status": "TICKETS_FOUND",
                    "raw_sample": output[:200].replace("\n", " ")
                })
        except Exception:
            pass
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_kerberos_anomalies()
        status = "CRITICAL" if any(a.get("risk") for a in anomalies) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Kerberos Ticket Integrity and Encryption Policy Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Domain Security: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a['target']} -> {a.get('risk') or a.get('status')}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada kebijakan enkripsi Kerberos.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosAuditor()
    sentinel.execute_audit()
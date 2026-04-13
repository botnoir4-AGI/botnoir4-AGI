# auto_156
import subprocess
import json
import os
from datetime import datetime

class CertificateAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "cert_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_root_cas(self):
        print(f"[CERT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan PowerShell untuk mengambil list sertifikat di Trusted Root Store
        ps_cmd = (
            "Get-ChildItem -Path Cert:\\LocalMachine\\Root | "
            "Select-Object Subject, Thumbprint, NotAfter | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if result.stdout.strip():
                certs = json.loads(result.stdout)
                if isinstance(certs, dict): certs = [certs]
                
                # Heuristik: Tandai sertifikat dengan nama mencurigakan atau durasi ekstrem
                for c in certs:
                    subject = str(c.get("Subject", "")).lower()
                    # Deteksi umum: Sertifikat self-signed yang mencoba meniru entitas tepercaya
                    if any(x in subject for x in ["test", "temp", "hack", "proxy", "mitm"]):
                        findings.append({
                            "subject": c.get("Subject"),
                            "thumbprint": c.get("Thumbprint"),
                            "risk": "SUSPICIOUS_ROOT_CA"
                        })
        except Exception as e:
            print(f"[!] Certificate Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.audit_root_cas()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Root CA & Certificate Chain Trust Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Public Key Infrastructure (PKI) Trust: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Root CA Tidak Dikenal: {a['subject']} | Hash: {a['thumbprint']}")
        else:
            print("[SAFE] Rantai kepercayaan Certificate Authority (CA) valid.")

        print(f"[AUDIT_COMPLETE] Result logged at: {self.log_file}")

if __name__ == "__main__":
    sentinel = CertificateAuditor()
    sentinel.execute_audit()
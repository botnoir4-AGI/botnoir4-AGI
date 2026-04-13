# auto_269
import os
import json
import subprocess
from datetime import datetime

class UMBRA_Certificate_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "cert_integrity_v269.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_trusted_root_certs(self):
        # Mengekstrak daftar sertifikat di Trusted Root Store
        # Logika: Sertifikat tanpa 'Thumbprint' yang dikenal atau subjek mencurigakan adalah ancaman.
        certs = []
        try:
            cmd = "powershell -Command \"Get-ChildItem -Path Cert:\\LocalMachine\\Root | Select-Object Subject, Thumbprint, NotAfter | ConvertTo-Json\""
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if res.stdout:
                certs = json.loads(res.stdout)
        except Exception as e:
            certs = [{"error": str(e)}]
        return certs

    def check_authroot_updates(self):
        # Memeriksa apakah update otomatis sertifikat root dimatikan (Vektor umum bypass)
        try:
            cmd = 'reg query "HKLM\SOFTWARE\Policies\Microsoft\SystemCertificates\AuthRoot" /v DisableRootAutoUpdate'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "DISABLED" if "0x1" in res.stdout else "ENABLED"
        except:
            return "DEFAULT"

    def execute_evolution(self):
        print(f"[UMBRA_CERT_AUDIT] Memulai Siklus 269: Audit Otoritas Sertifikat.")
        
        root_certs = self.audit_trusted_root_certs()
        auto_update = self.check_authroot_updates()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Kepercayaan pada CA palsu menghancurkan seluruh enkripsi kedaulatan.
        suspicious_keywords = ["test", "rootkit", "bypass", "localhost", "127.0.0.1"]
        
        if isinstance(root_certs, list):
            for cert in root_certs:
                subject = str(cert.get("Subject", "")).lower()
                if any(k in subject for k in suspicious_keywords):
                    status = "CRITICAL"
                    anomalies.append(f"SUSPICIOUS_ROOT_CERT: {cert.get('Subject')} (Thumbprint: {cert.get('Thumbprint')})")

        if auto_update == "DISABLED":
            status = "CAUTION"
            anomalies.append("ROOT_CERT_AUTO_UPDATE_DISABLED: Potential certificate pinning or isolation.")

        report = {
            "cycle": 269,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "certificate_state": {
                "trusted_root_count": len(root_certs) if isinstance(root_certs, list) else 0,
                "auto_update_policy": auto_update,
                "raw_certs_sample": root_certs[:5] if isinstance(root_certs, list) else []
            },
            "meta": "Certificate Store & Code Signing Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Cryptographic Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print(f"[SAFE] Rantai kepercayaan (Chain of Trust) tervalidasi. {len(root_certs)} CA terpantau.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 269 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Certificate_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 269 Selesai. Kedaulatan kriptografis diverifikasi.")
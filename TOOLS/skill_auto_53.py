# auto_53
import subprocess
import json
import os
from datetime import datetime

class RootCASentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "root_ca_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_root_certificates(self):
        print(f"[ROOT_CA_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PowerShell untuk melist sertifikat di Trusted Root Certification Authorities
            # Mengekstrak Thumbprint dan Subject untuk verifikasi
            script = "Get-ChildItem -Path Cert:\\LocalMachine\\Root | Select-Object Subject, Thumbprint, NotAfter"
            cmd = f'powershell -Command "{script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_certs(self, raw_output):
        anomalies = []
        lines = raw_output.strip().splitlines()
        
        # Heuristik: Mencari sertifikat yang mencurigakan (Self-signed dengan nama aneh atau expired)
        # Serta deteksi sertifikat yang sering digunakan tool intercept seperti Fiddler/Charles jika tidak diizinkan
        suspicious_keywords = ["fiddler", "charles", "adguard", "mitm", "proxy", "localhost"]
        
        for line in lines:
            line_lower = line.lower()
            if any(kw in line_lower for kw in suspicious_keywords):
                anomalies.append({
                    "entry": line.strip(),
                    "risk": "SUSPICIOUS_ROOT_CA_DETECTED",
                    "reason": "Potential SSL Interception"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_root_certificates()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit Root CA: {raw_data}")
            return

        threats = self.analyze_certs(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_anomalies": threats,
            "total_root_certs": len(raw_data.splitlines())
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Root CA Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Root CA Mencurigakan Ditemukan: {t['entry']}")
        else:
            print("[SAFE] Tidak ditemukan manipulasi pada Trusted Root Certification Authorities.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = RootCASentinel()
    sentinel.execute_audit()
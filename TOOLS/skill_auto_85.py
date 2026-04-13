# auto_85
import subprocess
import json
import os
from datetime import datetime

class VaultIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "vault_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_vault_credentials(self):
        print(f"[VAULT_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan cmdkey untuk melihat daftar kredensial yang tersimpan
        try:
            cmd = "cmdkey /list"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_VAULT_QUERY: {str(e)}"

    def analyze_entries(self, raw_data):
        anomalies = []
        if "Target:" not in raw_data:
            return anomalies

        # Heuristik: Mencari target kredensial yang tidak biasa atau berkaitan dengan cloud/RDP
        suspicious_keywords = ["LegacyGeneric", "WindowsLive", "Session", "RDP", "Virtualapp"]
        
        lines = raw_data.splitlines()
        current_target = None
        
        for line in lines:
            line = line.strip()
            if line.startswith("Target:"):
                current_target = line
                if any(kw in line for kw in suspicious_keywords):
                    anomalies.append({
                        "entry": line,
                        "type": "STORED_CREDENTIAL_FOUND",
                        "risk": "POTENTIAL_SESSION_HIJACK_TARGET"
                    })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_vault_credentials()
        threats = self.analyze_entries(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_vault_entries": threats,
            "raw_summary": raw_output[:300] if raw_output else "None"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Windows Vault Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Kredensial tersimpan ditemukan: {t['entry']}")
        else:
            print("[SAFE] Tidak ditemukan entri kredensial Windows Vault yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored: {self.log_file}")

if __name__ == "__main__":
    sentinel = VaultIntegritySentinel()
    sentinel.execute_audit()
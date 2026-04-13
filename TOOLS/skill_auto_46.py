# auto_46
import subprocess
import json
import os
from datetime import datetime

class VSSIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "vss_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_vss_status(self):
        print(f"[VSS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil daftar shadow copies yang ada di sistem
            cmd = "vssadmin list shadows"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_vss(self, raw_data):
        findings = []
        # Jika output mengandung pesan "No items found", ini bisa menjadi indikator pembersihan (wiper/ransomware)
        # pada sistem yang biasanya memiliki konfigurasi backup otomatis.
        if "No items found" in raw_data or len(raw_data.strip()) < 10:
            findings.append({
                "issue": "NO_SHADOW_COPIES_FOUND",
                "risk": "HIGH_IF_BACKUP_ENABLED",
                "description": "Indikasi penghapusan snapshot recovery."
            })
        
        # Hitung jumlah snapshot yang tersisa
        count = raw_data.count("Contents of shadow copy set ID")
        return findings, count

    def execute_audit(self):
        raw_output = self.get_vss_status()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit VSS: {raw_output}")
            return

        threats, snapshot_count = self.analyze_vss(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "snapshot_count": snapshot_count,
            "anomalies": threats,
            "raw_summary": raw_output[:300] if raw_output else "Empty"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] VSS Integrity: {report['status']}")
        print(f"[*] Total Shadow Copies aktif: {snapshot_count}")
        
        if threats:
            for t in threats:
                print(f"[!] ALERT: {t['issue']} - {t['description']}")
        else:
            print("[SAFE] Mekanisme Shadow Copy terdeteksi normal.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = VSSIntegritySentinel()
    sentinel.execute_audit()
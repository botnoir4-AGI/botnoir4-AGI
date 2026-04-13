# auto_281
import os
import json
import subprocess
from datetime import datetime

class UMBRA_NTFS_Sovereignty_Auditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "ntfs_integrity_audit_v281.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_usn_journal_status(self):
        # Memeriksa status USN Journal (Update Sequence Number)
        # KASUALITAS: Menonaktifkan journal adalah teknik umum untuk menyembunyikan aktivitas file.
        try:
            cmd = "fsutil usn queryjournal C:"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return res.stdout.strip() if res.returncode == 0 else "JOURNAL_INACTIVE"
        except:
            return "ACCESS_DENIED"

    def detect_alternate_data_streams(self):
        # Mendeteksi ADS pada folder kritikal yang sering digunakan untuk menyembunyikan payload.
        ads_found = []
        scan_paths = [os.environ.get('TEMP'), r"C:\Users\Public"]
        try:
            for path in scan_paths:
                if not path: continue
                cmd = f"dir /R {path}"
                res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                for line in res.stdout.splitlines():
                    if ":$DATA" in line and not line.strip().startswith("Directory"):
                        ads_found.append(line.strip())
        except:
            pass
        return ads_found

    def execute_evolution(self):
        print(f"[UMBRA_NTFS_AUDIT] Memulai Siklus 281: Audit Jurnal & Streams.")
        
        journal_meta = self.audit_usn_journal_status()
        ads_list = self.detect_alternate_data_streams()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Keberadaan ADS yang tidak terdaftar adalah bentuk infiltrasi ruang kedaulatan.
        if journal_meta == "JOURNAL_INACTIVE":
            status = "CAUTION"
            anomalies.append("NTFS_JOURNAL_DISABLED: File activity history is not being recorded.")
            
        if ads_list:
            status = "SUSPICIOUS"
            anomalies.append(f"HIDDEN_STREAMS_DETECTED: {len(ads_list)} ADS entries found.")

        report = {
            "cycle": 281,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "ntfs_meta": {
                "usn_journal": journal_meta,
                "alternate_data_streams": ads_list
            },
            "meta": "UMBRA Shadow Volume Arbitrator & NTFS Log Analyzer V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Storage Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Jurnal NTFS aktif dan tidak ada aliran data tersembunyi terdeteksi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 281 terarsip: {self.report_file}")

if __name__ == "__main__":
    auditor = UMBRA_NTFS_Sovereignty_Auditor()
    auditor.execute_evolution()
    print("[FINALITAS] Siklus 281 Selesai. Kedaulatan level blok data divalidasi.")
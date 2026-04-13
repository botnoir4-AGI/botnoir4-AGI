# auto_91
import os
import json
import subprocess
from datetime import datetime

class ADSIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ntfs_ads_audit.json")
        self.target_dirs = [
            os.environ.get('PUBLIC'),
            os.path.join(os.environ.get('USERPROFILE'), 'AppData\\Local\\Temp'),
            r"C:\Windows\Tasks"
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_ads(self):
        print(f"[ADS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        for directory in self.target_dirs:
            if not directory or not os.path.exists(directory):
                continue
            
            try:
                # Menggunakan perintah 'dir /R' untuk list stream tersembunyi
                cmd = f'dir /R "{directory}"'
                result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                
                lines = result.stdout.splitlines()
                for i in range(len(lines)):
                    if ":$DATA" in lines[i] and not lines[i].strip().startswith(directory):
                        # Ekstrak nama stream (format biasanya: filename.ext:streamname:$DATA)
                        parts = lines[i].split()
                        if len(parts) >= 2:
                            stream_info = parts[-1]
                            # Abaikan Zone.Identifier (metadata download standar Windows)
                            if "Zone.Identifier" not in stream_info:
                                findings.append({
                                    "directory": directory,
                                    "stream": stream_info,
                                    "raw_line": lines[i].strip(),
                                    "risk": "SUSPICIOUS_HIDDEN_DATA_STREAM"
                                })
            except Exception as e:
                print(f"[!] Scan Error di {directory}: {str(e)}")
        return findings

    def execute_audit(self):
        threats = self.scan_ads()
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_anomalies": threats,
            "scan_paths": self.target_dirs
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] NTFS ADS Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Terdeteksi Hidden Stream: {t['stream']} di {t['directory']}")
        else:
            print("[SAFE] Tidak ditemukan Alternate Data Streams (ADS) yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = ADSIntegritySentinel()
    sentinel.execute_audit()
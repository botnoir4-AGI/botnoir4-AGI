# auto_51
import os
import json
from datetime import datetime

class CloudExfilSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "cloud_exfil_audit.json")
        self.user_profile = os.environ.get('USERPROFILE')
        
        # Jalur sinkronisasi cloud standar
        self.cloud_paths = [
            os.path.join(self.user_profile, "OneDrive"),
            os.path.join(self.user_profile, "Dropbox"),
            os.path.join(self.user_profile, "Google Drive"),
            os.path.join(self.user_profile, "iCloudDrive")
        ]
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_exfiltration_risk(self):
        print(f"[CLOUD_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        # Target: File kompresi besar atau file database di folder cloud
        suspicious_ext = [".zip", ".rar", ".7z", ".sql", ".db", ".pfx", ".key"]
        
        for c_path in self.cloud_paths:
            if os.path.exists(c_path):
                try:
                    for root, _, files in os.walk(c_path):
                        for file in files:
                            if any(file.lower().endswith(ext) for ext in suspicious_ext):
                                full_path = os.path.join(root, file)
                                f_size = os.path.getsize(full_path)
                                
                                # Heuristik: File kompresi > 50MB di cloud folder adalah prioritas audit
                                if f_size > 50 * 1024 * 1024 or file.lower().endswith((".key", ".pfx")):
                                    anomalies.append({
                                        "path": full_path,
                                        "size_mb": round(f_size / (1024 * 1024), 2),
                                        "risk": "POTENTIAL_DATA_EXFILTRATION",
                                        "timestamp": datetime.now().isoformat()
                                    })
                except Exception as e:
                    print(f"[!] Error accessing {c_path}: {str(e)}")
        return anomalies

    def execute_audit(self):
        findings = self.scan_exfiltration_risk()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if findings else "SECURE",
            "detected_exfil_points": findings,
            "monitored_paths": [p for p in self.cloud_paths if os.path.exists(p)]
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Cloud Exfiltration Integrity: {report['status']}")
        if findings:
            for f in findings:
                print(f"[!] ALERT: Objek risiko tinggi di Cloud Storage: {f['path']} ({f['size_mb']} MB)")
        else:
            print("[SAFE] Tidak ditemukan pola exfiltration pada direktori Cloud Sync.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = CloudExfilSentinel()
    sentinel.execute_audit()
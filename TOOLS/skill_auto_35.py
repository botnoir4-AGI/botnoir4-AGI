# auto_35
import subprocess
import json
import os
from datetime import datetime

class PrivilegeSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "privilege_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_system_services(self):
        print(f"[PRIV_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil daftar service yang berjalan sebagai LocalSystem (hak tertinggi)
            cmd = 'wmic service where "startname=\'LocalSystem\' and state=\'Running\'" get name, displayname, pathname /format:csv'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout
        except subprocess.TimeoutExpired:
            return "ERROR: Timeout pada pengambilan data service."
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_services(self, raw_csv):
        suspicious = []
        lines = raw_csv.strip().split('\n')
        
        # Analisis jalur file service (Heuristik: Service di luar folder sistem standar)
        standard_paths = [r"c:\windows\system32", r"c:\windows\syswow64", r"c:\program files", r"c:\program files (x86)"]
        
        for line in lines:
            if line and not line.startswith("Node"):
                parts = line.split(',')
                if len(parts) >= 4:
                    name = parts[1]
                    path = parts[3].lower().strip()
                    
                    # Deteksi jika service berjalan dari folder user atau temp
                    if path and not any(p in path for p in standard_paths):
                        suspicious.append({
                            "service": name,
                            "path": path,
                            "risk": "NON_STANDARD_LOCATION"
                        })
        return suspicious

    def execute_audit(self):
        raw_data = self.get_system_services()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit: {raw_data}")
            return

        anomalies = self.analyze_services(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if anomalies else "STABLE",
            "anomalies": anomalies,
            "audit_type": "Privileged_Services"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Privilege Integrity: {report['status']}")
        if anomalies:
            for a in anomalies:
                print(f"[!] WARNING: Service '{a['service']}' berjalan dari lokasi asing: {a['path']}")
        else:
            print("[SAFE] Semua privileged services berjalan dari direktori terverifikasi.")
            
        print(f"[AUDIT_COMPLETE] Report disimpan di {self.log_file}")

if __name__ == "__main__":
    sentinel = PrivilegeSentinel()
    sentinel.execute_audit()
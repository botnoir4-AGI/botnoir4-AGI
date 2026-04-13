# auto_106
import os
import json
import glob
import subprocess
from datetime import datetime

class ShimIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "shim_audit.json")
        self.shim_path = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'AppPatch\\Custom')
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_custom_shims(self):
        print(f"[SHIM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            # Mencari database shim kustom (.sdb)
            sdb_files = glob.glob(os.path.join(self.shim_path, "*.sdb"))
            for sdb in sdb_files:
                stat = os.stat(sdb)
                findings.append({
                    "file": sdb,
                    "size": stat.st_size,
                    "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "risk": "SUSPICIOUS_CUSTOM_SHIM_DATABASE"
                })
        except Exception as e:
            print(f"[!] File Access Error: {str(e)}")
        return findings

    def check_shim_registry(self):
        # Mengecek registri Shim kustom yang terdaftar
        reg_cmd = 'reg query "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\AppCompatFlags\\Custom" /s'
        try:
            result = subprocess.run(reg_cmd, capture_output=True, text=True, shell=True)
            return result.stdout if result.returncode == 0 else "None"
        except:
            return "Query Failed"

    def execute_audit(self):
        sdb_findings = self.scan_custom_shims()
        reg_data = self.check_shim_registry()
        
        status = "CRITICAL" if sdb_findings else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_sdb": sdb_findings,
            "registry_summary": reg_data[:500] if reg_data else "No Custom Shims"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Application Shim Integrity: {status}")
        if sdb_findings:
            for s in sdb_findings:
                print(f"[!] ALERT: Custom SDB Terdeteksi: {os.path.basename(s['file'])}")
        else:
            print("[SAFE] Tidak ditemukan Custom Shim Database (SDB) yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = ShimIntegritySentinel()
    sentinel.execute_audit()
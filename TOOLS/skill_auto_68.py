# auto_68
import os
import json
import subprocess
from datetime import datetime

class WERIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wer_audit.json")
        self.wer_path = r"C:\ProgramData\Microsoft\Windows\WER\ReportQueue"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_symlink_anomalies(self):
        print(f"[WER_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        if not os.path.exists(self.wer_path):
            return [{"status": "PATH_NOT_FOUND", "path": self.wer_path}]

        try:
            # Menggunakan dir /AL untuk mendeteksi junction points atau symlinks di folder WER
            cmd = f'dir /AL /S "{self.wer_path}"'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if "SYMLINK" in result.stdout or "JUNCTION" in result.stdout:
                anomalies.append({
                    "reason": "DETECTED_REPARSE_POINT",
                    "details": result.stdout.strip(),
                    "risk": "POTENTIAL_LPE_EXPLOIT_SYMLINK"
                })
        except Exception as e:
            anomalies.append({"error": str(e)})
            
        return anomalies

    def audit_wer_permissions(self):
        try:
            # Audit ACL pada direktori WER untuk memastikan tidak ada akses 'Write' berlebih bagi User biasa
            cmd = f'icacls "{self.wer_path}"'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return result.stdout.strip()
        except:
            return "ACL_FETCH_FAILED"

    def execute_audit(self):
        symlink_threats = self.check_symlink_anomalies()
        acl_data = self.audit_wer_permissions()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if symlink_threats else "SECURE",
            "findings": symlink_threats,
            "acl_snapshot": acl_data
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] WER Subsystem Integrity: {report['status']}")
        if symlink_threats:
            for t in symlink_threats:
                print(f"[!] ALERT: Anomali Symlink di WER terdeteksi: {t.get('reason')}")
        else:
            print("[SAFE] Tidak ditemukan manipulasi Symlink/Junction pada ReportQueue.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = WERIntegritySentinel()
    sentinel.execute_audit()
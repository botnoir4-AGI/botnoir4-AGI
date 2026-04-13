# auto_145
import subprocess
import json
import os
import hashlib
from datetime import datetime

class VSSSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "vss_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_vss_status(self):
        print(f"[VSS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Cek keberadaan Shadow Copies melalui vssadmin
        try:
            result = subprocess.run(["vssadmin", "list", "shadows"], capture_output=True, text=True, shell=True)
            if "No items found" in result.stdout or result.returncode != 0:
                findings.append({
                    "metric": "VSS_AVAILABILITY",
                    "status": "NOT_FOUND",
                    "risk": "HIGH_RANSOMWARE_PREP_INDICATOR"
                })
            else:
                findings.append({"metric": "VSS_AVAILABILITY", "status": "ACTIVE"})
        except Exception as e:
            print(f"[!] VSS Check Error: {e}")

        # 2. Audit Event Logs untuk eksekusi perintah penghapusan shadow
        # Mencari Event ID 4688 dengan command line 'delete shadows'
        try:
            ps_cmd = "Get-WinEvent -FilterHashtable @{LogName='Security';ID=4688} -MaxEvents 50 | Where-Object {$_.Message -like '*vssadmin*delete*'} | ConvertTo-Json"
            audit_log = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if audit_log.stdout.strip():
                findings.append({
                    "metric": "VSS_DELETION_ATTEMPT",
                    "status": "DETECTED",
                    "risk": "CRITICAL"
                })
        except Exception:
            pass

        return findings

    def execute_audit(self):
        results = self.audit_vss_status()
        is_critical = any(f.get("risk") == "HIGH_RANSOMWARE_PREP_INDICATOR" or f.get("status") == "DETECTED" for f in results)
        status = "CRITICAL" if is_critical else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": results,
            "action": "VSS Integrity & Shadow Copy Validation"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Backup & Rollback Integrity: {status}")
        for f in results:
            print(f"[*] {f['metric']}: {f['status']} {f.get('risk', '')}")

        if is_critical:
            print("[!!!] WARNING: Shadow Copies hilang atau upaya penghapusan terdeteksi!")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = VSSSentinel()
    sentinel.execute_audit()
# auto_50
import os
import json
from datetime import datetime

class CredentialExposureSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "credential_audit.json")
        self.target_patterns = ["lsass.dmp", "sam.bak", "system.bak", "security.bak", "mimikatz"]
        self.scan_dirs = [r"C:\Users\Public", r"C:\Windows\Temp", os.path.expanduser("~\\Downloads")]
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_for_leaks(self):
        print(f"[CRED_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        for s_dir in self.scan_dirs:
            if os.path.exists(s_dir):
                try:
                    for root, _, files in os.walk(s_dir):
                        for file in files:
                            file_lower = file.lower()
                            if any(pattern in file_lower for pattern in self.target_patterns):
                                full_path = os.path.join(root, file)
                                findings.append({
                                    "file": full_path,
                                    "size_bytes": os.path.getsize(full_path),
                                    "detected_pattern": file_lower,
                                    "timestamp": datetime.now().isoformat()
                                })
                except Exception as e:
                    print(f"[!] Error scanning {s_dir}: {str(e)}")
        return findings

    def execute_audit(self):
        leaks = self.scan_for_leaks()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if leaks else "SECURE",
            "findings": leaks,
            "monitored_directories": self.scan_dirs
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Credential Integrity: {report['status']}")
        if leaks:
            for l in leaks:
                print(f"[!] DANGER: File sensitif/dump ditemukan: {l['file']}")
        else:
            print("[SAFE] Tidak ditemukan artefak pencurian kredensial di lokasi umum.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = CredentialExposureSentinel()
    sentinel.execute_audit()
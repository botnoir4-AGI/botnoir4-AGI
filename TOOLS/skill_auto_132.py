# auto_132
import os
import hashlib
import json
from datetime import datetime

class OSBackdoorAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "os_backdoor_audit.json")
        self.target_files = [
            r"C:\Windows\System32\sethc.exe",
            r"C:\Windows\System32\utilman.exe",
            r"C:\Windows\System32\osk.exe",
            r"C:\Windows\System32\DisplaySwitch.exe",
            r"C:\Windows\System32\AtBroker.exe"
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_file_hash(self, filepath):
        try:
            sha256_hash = hashlib.sha256()
            with open(filepath, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception:
            return None

    def execute_audit(self):
        print(f"[BACKDOOR_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Heuristik: Jika ukuran file sethc.exe identik dengan cmd.exe, indikasi hijack 99%
        cmd_hash = self.get_file_hash(r"C:\Windows\System32\cmd.exe")
        
        for target in self.target_files:
            if os.path.exists(target):
                current_hash = self.get_file_hash(target)
                is_hijacked = (current_hash == cmd_hash)
                
                findings.append({
                    "file": target,
                    "hash": current_hash,
                    "status": "HIJACKED" if is_hijacked else "CLEAN"
                })
                
                if is_hijacked:
                    print(f"[!] ALERT: Accessibility Hijack Terdeteksi pada: {target}")

        status = "CRITICAL" if any(f["status"] == "HIJACKED" for f in findings) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "results": findings,
            "meta": "Sticky Keys & Utilman Backdoor Audit"
        }

        with open(self.log_file, "w") as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] OS Accessibility Integrity: {status}")
        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = OSBackdoorAuditor()
    auditor.execute_audit()
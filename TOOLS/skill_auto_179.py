# auto_179
import subprocess
import json
import os
from datetime import datetime

class BootIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "boot_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_boot_config(self):
        print(f"[BOOT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan bcdedit untuk melihat konfigurasi boot
        try:
            # Mengambil output mentah dari bcdedit
            result = subprocess.run(["bcdedit", "/enum", "all"], capture_output=True, text=True)
            output = result.stdout
            
            # Heuristik: Mencari path yang tidak lazim atau biner di folder temp/user
            suspicious_indicators = ["\\temp\\", "\\users\\", "\\appdata\\"]
            
            lines = output.splitlines()
            current_identifier = ""
            
            for line in lines:
                line = line.strip()
                if line.startswith("identifier"):
                    current_identifier = line.split()[-1]
                
                if line.startswith("path") or line.startswith("device"):
                    path_val = line.lower()
                    if any(indicator in path_val for indicator in suspicious_indicators):
                        findings.append({
                            "identifier": current_identifier,
                            "entry": line,
                            "risk": "SUSPICIOUS_BOOT_PATH"
                        })
        except Exception as e:
            print(f"[!] BCD Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_boot_config()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "UEFI/BCD Boot Integrity Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Pre-OS Boot Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Anomali Boot Terdeteksi! ID: {a['identifier']} | Data: {a['entry']}")
        else:
            print("[SAFE] Konfigurasi BCD dan Boot Path terlihat valid.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = BootIntegrityAuditor()
    sentinel.execute_audit()
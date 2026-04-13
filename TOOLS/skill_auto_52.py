# auto_52
import subprocess
import json
import os
import re
from datetime import datetime

class FileSystemSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "fs_integrity_audit.json")
        self.critical_paths = [r"C:\Windows\System32", r"C:\Windows\SysWOW64"]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_usn_journal(self):
        print(f"[FS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan fsutil untuk melihat status journal (deteksi jika di-disable oleh wiper)
            cmd = "fsutil usn queryjournal C:"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_USN: {str(e)}"

    def scan_suspicious_files(self):
        anomalies = []
        # Pattern: Ekstensi ganda (misal: .pdf.exe) atau spasi di akhir nama file
        pattern = re.compile(r".*\.(exe|dll|sys|ps1|vbs)\.(exe|dll|sys|ps1|vbs)$|.* \.(exe|dll)$")
        
        for path in self.critical_paths:
            if os.path.exists(path):
                try:
                    with os.scandir(path) as it:
                        for entry in it:
                            if entry.is_file():
                                if pattern.match(entry.name.lower()) or entry.name.startswith(".."):
                                    anomalies.append({
                                        "path": entry.path,
                                        "reason": "SUSPICIOUS_NAMING_CONVENTION",
                                        "size": entry.stat().st_size
                                    })
                except PermissionError:
                    continue
        return anomalies

    def execute_audit(self):
        journal_status = self.audit_usn_journal()
        file_threats = self.scan_suspicious_files()
        
        is_risky = "ERROR" in journal_status or len(file_threats) > 0
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if is_risky else "SECURE",
            "usn_journal_state": journal_status.strip(),
            "detected_files": file_threats
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] FileSystem Integrity: {report['status']}")
        if file_threats:
            for t in file_threats:
                print(f"[!] ALERT: File mencurigakan di folder sistem: {t['path']}")
        
        if "ERROR" in journal_status:
             print("[!] WARNING: USN Journal tidak dapat diakses atau dinonaktifkan.")
        else:
            print("[SAFE] Journal aktif. Tidak ada anomali penamaan file di direktori kritis.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = FileSystemSentinel()
    sentinel.execute_audit()
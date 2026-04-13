# auto_89
import os
import json
import glob
from datetime import datetime

class OfficePersistenceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "office_audit.json")
        self.user_profile = os.environ.get('USERPROFILE')
        self.target_paths = [
            os.path.join(self.user_profile, r"AppData\Roaming\Microsoft\Templates"),
            os.path.join(self.user_profile, r"AppData\Roaming\Microsoft\Word\Startup"),
            os.path.join(self.user_profile, r"AppData\Roaming\Microsoft\Excel\XLSTART")
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_templates(self):
        print(f"[OFFICE_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        for path in self.target_paths:
            if os.path.exists(path):
                # Mencari file macro-enabled (.dotm, .docm, .xlsm, .xltm)
                files = glob.glob(os.path.join(path, "*.*m"))
                for file in files:
                    stat = os.stat(file)
                    findings.append({
                        "file": file,
                        "size": stat.st_size,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "risk": "POTENTIAL_MACRO_PERSISTENCE"
                    })
        return findings

    def execute_audit(self):
        template_findings = self.scan_templates()
        
        # Heuristik: Tandai file yang dimodifikasi baru-baru ini atau di folder Startup
        threats = [f for f in template_findings if "Startup" in f['file'] or "XLSTART" in f['file']]
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_files": template_findings,
            "critical_threats": threats
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Office Template Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: File autostart Office terdeteksi: {os.path.basename(t['file'])}")
        else:
            print("[SAFE] Tidak ditemukan template Office atau file XLSTART yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = OfficePersistenceSentinel()
    sentinel.execute_audit()
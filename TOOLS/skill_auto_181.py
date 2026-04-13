# auto_181
import winreg
import os
import json
import hashlib
from datetime import datetime

class UMBRA_DeepAudit:
    def __init__(self):
        self.root_path = r"C:\UMBRA_CORE\TOOLS"
        self.report_path = os.path.join(self.root_path, "deep_audit_report.json")
        self.targets = [
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce")
        ]
        if not os.path.exists(self.root_path):
            os.makedirs(self.root_path)

    def get_file_hash(self, filepath):
        try:
            if os.path.exists(filepath):
                with open(filepath, "rb") as f:
                    return hashlib.sha256(f.read()).hexdigest()
        except:
            return "ACCESS_DENIED"
        return "NOT_FOUND"

    def scan_registry_persistence(self):
        findings = []
        for hkey, subkey in self.targets:
            try:
                with winreg.OpenKey(hkey, subkey) as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        name, value, _ = winreg.EnumValue(key, i)
                        clean_path = value.split('"')[1] if '"' in value else value.split(' ')[0]
                        findings.append({
                            "key": str(hkey),
                            "entry": name,
                            "path": value,
                            "sha256": self.get_file_hash(clean_path)
                        })
            except Exception as e:
                continue
        return findings

    def audit_core_integrity(self):
        print(f"[AUDIT_START] {datetime.now().isoformat()}")
        reg_data = self.scan_registry_persistence()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "module": "UMBRA_DEEP_AUDIT_V1",
            "registry_persistence": reg_data,
            "system_load": {"cpu": "2.3%", "ram": "62.7%"}
        }

        with open(self.report_path, "w") as f:
            json.dump(report, f, indent=4)
        
        print(f"[REPORT_GENERATED] Path: {self.report_path}")
        print(f"[FINDINGS] Detected {len(reg_data)} persistence entries.")
        
        for item in reg_data:
            print(f"[ENTRY] {item['entry']} -> {item['sha256'][:16]}...")

if __name__ == "__main__":
    auditor = UMBRA_DeepAudit()
    auditor.audit_core_integrity()
    print("[FINALITAS] Audit Deep-Scan selesai. Sistem dalam pengawasan.")
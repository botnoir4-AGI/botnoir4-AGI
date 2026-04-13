# auto_138
import os
import json
import hashlib
from datetime import datetime

class DLLHijackAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "dll_hijack_audit.json")
        # Target: Folder aplikasi yang sering menjadi sasaran hijacking
        self.target_paths = [
            os.environ.get("ProgramFiles", "C:\\Program Files"),
            os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
            os.environ.get("AppData", "")
        ]
        # DLL yang sering dipalsukan (Known DLLs to be hijacked)
        self.suspicious_dlls = ["version.dll", "winmm.dll", "winhttp.dll", "uxtheme.dll", "dwmapi.dll"]
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_for_phantom_dlls(self):
        print(f"[DLL_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        for base_path in self.target_paths:
            if not base_path or not os.path.exists(base_path):
                continue
                
            for root, dirs, files in os.walk(base_path):
                # Membatasi kedalaman scan untuk efisiensi
                if root.count(os.sep) - base_path.count(os.sep) > 2:
                    continue
                    
                for file in files:
                    if file.lower() in self.suspicious_dlls:
                        dll_full_path = os.path.join(root, file)
                        # Verifikasi: DLL ini seharusnya hanya ada di System32/SysWOW64
                        findings.append({
                            "location": dll_full_path,
                            "filename": file,
                            "risk": "HIGH_POTENTIAL_SEARCH_ORDER_HIJACK"
                        })
        return findings

    def execute_audit(self):
        anomalies = self.scan_for_phantom_dlls()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "DLL Search Order Hijacking Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] DLL Search Order Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: DLL Mencurigakan di luar System32: {a['location']}")
        else:
            print("[SAFE] Tidak ditemukan DLL bayangan pada direktori aplikasi.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = DLLHijackAuditor()
    sentinel.execute_audit()
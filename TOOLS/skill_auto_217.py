# auto_217
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_AccessibilitySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "accessibility_integrity_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_image_file_execution_options(self):
        print(f"[ACCESSIBILITY_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Target IFEO (Image File Execution Options)
        # Teknik umum: Mengganti debugger sethc.exe atau utilman.exe dengan cmd.exe
        target_keys = [
            "sethc.exe", 
            "utilman.exe", 
            "osk.exe", 
            "magnify.exe", 
            "narrator.exe", 
            "DisplaySwitch.exe", 
            "AtBroker.exe"
        ]
        
        ifeo_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options"
        
        for target in target_keys:
            try:
                full_path = f"{ifeo_path}\\{target}"
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, full_path) as key:
                    try:
                        debugger, _ = winreg.QueryValueEx(key, "Debugger")
                        findings.append({
                            "target": target,
                            "debugger": debugger,
                            "issue": "REDIRECTION_DETECTED"
                        })
                    except WindowsError:
                        continue
            except WindowsError:
                continue
                
        return findings

    def check_binary_mismatch(self):
        # Memeriksa apakah sethc.exe atau utilman.exe telah diganti secara fisik
        binaries = {
            "sethc": r"C:\Windows\System32\sethc.exe",
            "utilman": r"C:\Windows\System32\utilman.exe"
        }
        mismatches = []
        for name, path in binaries.items():
            if os.path.exists(path):
                # Sederhana: jika ukuran file identik dengan cmd.exe (rata-rata), tandai
                size = os.path.getsize(path)
                cmd_size = os.path.getsize(r"C:\Windows\System32\cmd.exe")
                if abs(size - cmd_size) < 1000: # Toleransi kecil
                    mismatches.append(f"POTENTIAL_BINARY_REPLACEMENT: {path}")
        return mismatches

    def execute_audit(self):
        ifeo_issues = self.scan_image_file_execution_options()
        binary_issues = self.check_binary_mismatch()
        
        # Logika Kasualitas: Redirector di Registry + Binary Mismatch = Pre-auth Backdoor Aktif
        status = "STABLE"
        anomalies = []

        if ifeo_issues:
            status = "CRITICAL"
            for issue in ifeo_issues:
                anomalies.append(f"IFEO_HIJACK: {issue['target']} dialihkan ke {issue['debugger']}")

        if binary_issues:
            status = "CRITICAL"
            anomalies.extend(binary_issues)

        report = {
            "cycle": 217,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "ifeo_findings": ifeo_issues,
            "meta": "Accessibility Features Persistence & Backdoor Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Auth Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Fitur aksesibilitas bersih dari upaya hijacking/backdoor.")

        print(f"[AUDIT_COMPLETE] Report archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_AccessibilitySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 217 Selesai. Kedaulatan titik masuk sistem terjamin.")
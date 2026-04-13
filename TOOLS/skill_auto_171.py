# auto_171
import winreg
import json
import os
from datetime import datetime

class PrintMonitorAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "print_monitor_audit.json")
        self.reg_path = r"SYSTEM\CurrentControlSet\Control\Print\Monitors"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_monitors(self):
        print(f"[PRINT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Whitelist Monitor standar Windows
        trusted_monitors = [
            "Local Port", "Standard TCP/IP Port", "WSD Port", 
            "USB Monitor", "Microsoft Shared Fax Monitor", "AppV Named Pipe Monitor"
        ]
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as key:
                i = 0
                while True:
                    try:
                        monitor_name = winreg.EnumKey(key, i)
                        if monitor_name not in trusted_monitors:
                            # Ambil path DLL dari monitor kustom
                            try:
                                with winreg.OpenKey(key, monitor_name) as subkey:
                                    dll_name, _ = winreg.QueryValueEx(subkey, "Driver")
                                    findings.append({
                                        "monitor": monitor_name,
                                        "dll": dll_name,
                                        "risk": "UNAUTHORIZED_PRINT_MONITOR"
                                    })
                            except FileNotFoundError:
                                findings.append({
                                    "monitor": monitor_name,
                                    "dll": "NOT_FOUND",
                                    "risk": "SUSPICIOUS_EMPTY_MONITOR"
                                })
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_monitors()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Print Spooler Monitor Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Spooler Subsystem Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Monitor Kustom Terdeteksi: {a['monitor']} -> DLL: {a['dll']}")
        else:
            print("[SAFE] Tidak ditemukan Print Monitor yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = PrintMonitorAuditor()
    auditor.execute_audit()
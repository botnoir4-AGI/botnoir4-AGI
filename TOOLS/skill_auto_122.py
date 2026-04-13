# auto_122
import winreg
import json
import os
from datetime import datetime

class PrintMonitorSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "print_monitor_audit.json")
        self.reg_path = r"SYSTEM\CurrentControlSet\Control\Print\Monitors"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_monitors(self):
        print(f"[PRINT_MONITOR_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        # Daftar monitor standar Windows
        trusted_monitors = [
            "Local Port", "Standard TCP/IP Port", "USB Monitor", 
            "WSD Port", "Microsoft Shared Fax Monitor", "AppContainer"
        ]
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as key:
                i = 0
                while True:
                    try:
                        monitor_name = winreg.EnumKey(key, i)
                        if monitor_name not in trusted_monitors:
                            with winreg.OpenKey(key, monitor_name) as subkey:
                                try:
                                    dll, _ = winreg.QueryValueEx(subkey, "Driver")
                                    # Heuristik: Tandai jika DLL tidak berada di System32
                                    if "system32" not in dll.lower():
                                        findings.append({
                                            "monitor_name": monitor_name,
                                            "dll_path": dll,
                                            "risk": "SUSPICIOUS_PRINT_MONITOR_DLL"
                                        })
                                except FileNotFoundError:
                                    findings.append({
                                        "monitor_name": monitor_name,
                                        "dll_path": "NOT_FOUND",
                                        "risk": "NON_STANDARD_MONITOR_ENTRY"
                                    })
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.audit_monitors()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "audit_type": "Print Spooler Persistence Hijack"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Print Subsystem Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Monitor Mencurigakan Terdeteksi: {a['monitor_name']} -> {a['dll_path']}")
        else:
            print("[SAFE] Tidak ditemukan Print Monitor kustom yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = PrintMonitorSentinel()
    sentinel.execute_audit()
# auto_94
import os
import json
import winreg
from datetime import datetime

class PrintMonitorSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "print_monitor_audit.json")
        self.reg_path = r"SYSTEM\CurrentControlSet\Control\Print\Monitors"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_monitors(self):
        print(f"[PRINT_MONITOR_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as root_key:
                i = 0
                while True:
                    try:
                        monitor_name = winreg.EnumKey(root_key, i)
                        monitor_subpath = f"{self.reg_path}\\{monitor_name}"
                        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, monitor_subpath) as sub_key:
                            try:
                                dll_name, _ = winreg.QueryValueEx(sub_key, "Driver")
                                # Daftar monitor standar Windows yang diizinkan
                                trusted_dlls = ["localmon.dll", "tcpmon.dll", "usbmon.dll", "wsdmon.dll", "pjlmon.dll"]
                                if dll_name.lower() not in trusted_dlls:
                                    findings.append({
                                        "monitor_name": monitor_name,
                                        "dll_path": dll_name,
                                        "risk": "UNTRUSTED_PRINT_MONITOR_DLL"
                                    })
                            except FileNotFoundError:
                                pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.scan_monitors()
        status = "CRITICAL" if anomalies else "SECURE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "mitigation": "Verify any non-standard DLLs in System32 and check digital signatures."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Print Spooler Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Third-party Print Monitor terdeteksi: {a['dll_path']} ({a['monitor_name']})")
        else:
            print("[SAFE] Tidak ditemukan manipulasi pada Print Monitors.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = PrintMonitorSentinel()
    sentinel.execute_audit()
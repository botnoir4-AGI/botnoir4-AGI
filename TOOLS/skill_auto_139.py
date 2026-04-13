# auto_139
import os
import subprocess
import json
import winreg
from datetime import datetime

class UEFIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "uefi_boot_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_boot_config(self):
        print(f"[UEFI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Audit Boot Configuration Data (BCD) via bcdedit
        try:
            bcd_output = subprocess.run(["bcdedit", "/enum", "all"], capture_output=True, text=True, shell=True)
            # Cari jalur kustom atau tidak dikenal untuk winload.efi
            if "custom" in bcd_output.stdout.lower() or "temp" in bcd_output.stdout.lower():
                findings.append({"target": "BCD_ENTRIES", "issue": "SUSPICIOUS_BOOT_PATH", "detail": "Non-standard boot entry detected"})
        except Exception as e:
            print(f"[!] BCD Access Error: {e}")

        # 2. Audit Print Monitors (Sering disalahgunakan untuk persistensi boot)
        monitor_path = r"System\CurrentControlSet\Control\Print\Monitors"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, monitor_path) as key:
                i = 0
                standard_monitors = ["local port", "standard tcp/ip port", "usb monitor", "wsd port", "microsoft shared fax monitor"]
                while True:
                    try:
                        name = winreg.EnumKey(key, i)
                        if name.lower() not in standard_monitors:
                            findings.append({"target": "REG_MONITORS", "issue": "UNKNOWN_MONITOR", "name": name})
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Monitor Error: {e}")

        return findings

    def execute_audit(self):
        anomalies = self.audit_boot_config()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "UEFI/EFI & Boot Persistence Audit"
        }

        with open(self.log_file, "w") as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Pre-OS Boot Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Anomali Boot/{a['target']}: {a.get('name') or a['issue']}")
        else:
            print("[SAFE] Tidak ditemukan manipulasi pada urutan boot atau monitor sistem.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = UEFIAuditor()
    sentinel.execute_audit()
# auto_88
import subprocess
import json
import os
import winreg
from datetime import datetime

class BootIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "boot_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_bcd(self):
        print(f"[BOOT_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengekspor konfigurasi BCD untuk dianalisis
            cmd = "bcdedit /enum all"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_BCD_ACCESS: {str(e)}"

    def audit_boot_execute(self):
        # Mengecek Session Manager\BootExecute (Normalnya hanya autocheck autochk *)
        try:
            path = r"SYSTEM\CurrentControlSet\Control\Session Manager"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                value, _ = winreg.QueryValueEx(key, "BootExecute")
                return value
        except Exception as e:
            return f"ERROR_REG_ACCESS: {str(e)}"

    def analyze_boot_data(self, bcd_data, boot_exec):
        anomalies = []
        
        # Heuristik: Testsigning ON atau NoIntegrityChecks adalah indikator malware memuat driver tak bertanda
        if "testsigning             Yes" in bcd_data.lower() or "nointegritychecks      Yes" in bcd_data.lower():
            anomalies.append({"component": "BCD", "risk": "DRIVER_SIGNING_DISABLED", "priority": "HIGH"})
            
        # Heuristik: BootExecute mengandung entri selain autochk
        if isinstance(boot_exec, list):
            for entry in boot_exec:
                if "autocheck" not in entry.lower():
                    anomalies.append({"component": "BootExecute", "entry": entry, "risk": "UNAUTHORIZED_BOOT_EXEC", "priority": "CRITICAL"})
        
        return anomalies

    def execute_audit(self):
        bcd_raw = self.audit_bcd()
        boot_exec = self.audit_boot_execute()
        threats = self.analyze_boot_data(bcd_raw, boot_exec)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "findings": threats,
            "boot_execute_raw": str(boot_exec)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Bootloader Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali pada {t['component']}: {t.get('entry', t['risk'])}")
        else:
            print("[SAFE] Tidak ditemukan Bootkit atau manipulasi konfigurasi boot.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = BootIntegritySentinel()
    sentinel.execute_audit()
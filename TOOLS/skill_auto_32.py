# auto_32
import os
import winreg
import json
from datetime import datetime

class RegistryWatchdog:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.registry_log = os.path.join(self.output_dir, "registry_audit.json")
        self.critical_keys = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Lsa")
        ]
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_registry(self):
        print(f"[REGISTRY_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}

        for hkey, path in self.critical_keys:
            key_name = "HKLM" if hkey == winreg.HKEY_LOCAL_MACHINE else "HKCU"
            full_path = f"{key_name}\\{path}"
            findings[full_path] = []
            
            try:
                with winreg.OpenKey(hkey, path, 0, winreg.KEY_READ) as key:
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            findings[full_path].append({"name": name, "value": value})
                            i += 1
                        except OSError:
                            break
            except Exception as e:
                findings[full_path] = f"ACCESS_DENIED: {str(e)}"

        return findings

    def execute_audit(self):
        registry_data = self.scan_registry()
        
        # Logic Kasualitas: Deteksi entri asing di Run Keys
        threats = []
        for path, values in registry_data.items():
            if isinstance(values, list):
                for entry in values:
                    # Heuristik: Entry yang menunjuk ke folder Temp/Downloads
                    val_lower = str(entry['value']).lower()
                    if "temp" in val_lower or "downloads" in val_lower:
                        threats.append(f"SUSPICIOUS_RUN_KEY: {entry['name']} -> {entry['value']}")

        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "SECURE" if not threats else "WARNING",
            "threats": threats,
            "snapshot": registry_data
        }

        with open(self.registry_log, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Registry Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] {t}")
        else:
            print("[SAFE] No suspicious persistence found in monitored keys.")

        print(f"[AUDIT_COMPLETE] Report saved to {self.registry_log}")

if __name__ == "__main__":
    watchdog = RegistryWatchdog()
    watchdog.execute_audit()
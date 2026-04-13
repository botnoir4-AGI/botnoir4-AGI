# auto_96
import os
import json
import winreg
from datetime import datetime

class TelemetrySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "telemetry_audit.json")
        self.target_keys = [
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\TelemetryController",
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\AppInventory"
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_telemetry_commands(self):
        print(f"[TELEMETRY_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        for base_path in self.target_keys:
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_path) as key:
                    i = 0
                    while True:
                        try:
                            sub_key_name = winreg.EnumKey(key, i)
                            full_path = f"{base_path}\\{sub_key_name}"
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, full_path) as sub_key:
                                try:
                                    # Mencari nilai 'Command' yang sering di-hijack
                                    cmd_val, _ = winreg.QueryValueEx(sub_key, "Command")
                                    if cmd_val:
                                        findings.append({
                                            "path": full_path,
                                            "command": cmd_val,
                                            "risk": "POTENTIAL_TELEMETRY_HIJACK"
                                        })
                                except FileNotFoundError:
                                    pass
                            i += 1
                        except OSError:
                            break
            except FileNotFoundError:
                continue
        return findings

    def execute_audit(self):
        anomalies = self.scan_telemetry_commands()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "note": "CompatTelRunner.exe execution hooks audit."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Telemetry Controller Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Mencurigakan - {a['command']} ditemukan di {a['path']}")
        else:
            print("[SAFE] Tidak ditemukan instruksi 'Command' pada Telemetry Controller.")

        print(f"[AUDIT_COMPLETE] Log stored: {self.log_file}")

if __name__ == "__main__":
    sentinel = TelemetrySentinel()
    sentinel.execute_audit()
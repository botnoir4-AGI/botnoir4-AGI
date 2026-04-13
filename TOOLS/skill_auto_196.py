# auto_196
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_StartupSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "startup_audit_v1.json")
        self.hive_targets = [
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run")
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_registry_startup(self):
        print(f"[STARTUP_AUDIT_INIT] {datetime.now().isoformat()}")
        entries = []
        for hive, subkey in self.hive_targets:
            try:
                key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
                for i in range(0, winreg.QueryInfoKey(key)[1]):
                    name, value, _ = winreg.EnumValue(key, i)
                    entries.append({"key": subkey, "name": name, "value": value})
                winreg.CloseKey(key)
            except WindowsError:
                continue
        return entries

    def scan_alternate_data_streams(self):
        # Deteksi ADS di folder kritis (sering digunakan untuk menyembunyikan payload)
        findings = []
        target_dirs = [r"C:\Users\Public", os.environ.get('TEMP')]
        for d in target_dirs:
            if not d or not os.path.exists(d): continue
            try:
                # Menggunakan streams.exe (jika ada) atau command dir /R via cmd
                cmd = f'cmd /c "dir /R {d}"'
                res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                if ":" in res.stdout:
                    for line in res.stdout.splitlines():
                        if ":$DATA" in line and not line.strip().startswith("Directory"):
                            findings.append({"dir": d, "raw": line.strip()})
            except:
                continue
        return findings

    def execute_audit(self):
        reg_entries = self.scan_registry_startup()
        ads_entries = self.scan_alternate_data_streams()
        
        # Logika Finalitas: Startup di luar Program Files/System32 adalah anomali
        status = "STABLE"
        anomalies = []
        
        trusted_paths = ["system32", "program files", "windows"]
        for entry in reg_entries:
            val = entry['value'].lower()
            if not any(tp in val for tp in trusted_paths):
                if "temp" in val or "appdata" in val:
                    status = "CRITICAL"
                    anomalies.append(f"SUSPICIOUS_REG_STARTUP: {entry['name']} -> {entry['value']}")
        
        if ads_entries:
            status = "CAUTION"
            for ads in ads_entries:
                anomalies.append(f"ADS_DETECTED: {ads['raw']}")

        report = {
            "cycle": 196,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "registry_count": len(reg_entries),
            "ads_found": len(ads_entries),
            "anomalies": anomalies,
            "meta": "Windows Startup & Hidden Streams Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Startup & ADS Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan persistensi startup atau data stream tersembunyi.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_StartupSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 196 Selesai. Kedaulatan persistensi diverifikasi.")
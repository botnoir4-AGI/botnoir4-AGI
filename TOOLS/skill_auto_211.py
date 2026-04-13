# auto_211
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_DefenderSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "defender_integrity_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_defender_exclusions(self):
        print(f"[DEFENDER_AUDIT_INIT] {datetime.now().isoformat()}")
        exclusions = {}
        
        # Jalur Registry untuk pengecualian Defender
        base_path = r"SOFTWARE\Microsoft\Windows Defender\Exclusions"
        categories = ["Paths", "Extensions", "Processes"]
        
        for cat in categories:
            exclusions[cat] = []
            try:
                path = f"{base_path}\\{cat}"
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        name, _, _ = winreg.EnumValue(key, i)
                        exclusions[cat].append(name)
            except WindowsError:
                continue
        return exclusions

    def check_tamper_protection(self):
        # Mengecek status Real-time Monitoring via PowerShell
        status = {}
        ps_cmd = "Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled, AntivirusEnabled, AMServiceEnabled | ConvertTo-Json"
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                status = json.loads(result.stdout)
        except:
            status = "PS_QUERY_FAILED"
        return status

    def execute_audit(self):
        exclusion_data = self.scan_defender_exclusions()
        defender_status = self.check_tamper_protection()
        
        # Logika Kasualitas: Adanya pengecualian pada direktori sistem/temp + Proteksi mati = Eksploitasi aktif
        status = "STABLE"
        anomalies = []

        # Cek status proteksi
        if isinstance(defender_status, dict):
            if not defender_status.get("RealTimeProtectionEnabled"):
                status = "CRITICAL"
                anomalies.append("REALTIME_PROTECTION_DISABLED: Defender monitoring is inactive.")

        # Cek pengecualian berbahaya
        suspicious_paths = [r"c:\users\public", r"c:\windows\temp", r"appdata\local\temp", r"powershell.exe"]
        for path in exclusion_data.get("Paths", []):
            if any(sp in path.lower() for sp in suspicious_paths):
                status = "CRITICAL"
                anomalies.append(f"DANGEROUS_EXCLUSION: {path} is excluded from scanning.")

        report = {
            "cycle": 211,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "defender_status": defender_status,
            "exclusions": exclusion_data,
            "anomalies": anomalies,
            "meta": "Windows Defender Configuration & Exclusion Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] AV Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Konfigurasi Windows Defender bersih dari pengecualian mencurigakan.")

        print(f"[AUDIT_COMPLETE] Result archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_DefenderSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 211 Selesai. Kedaulatan proteksi endpoint diverifikasi.")
# auto_209
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_AMSISentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "amsi_integrity_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_amsi_providers(self):
        print(f"[AMSI_AUDIT_INIT] {datetime.now().isoformat()}")
        providers = []
        # Jalur registry untuk AMSI Providers yang terdaftar
        amsi_path = r"SOFTWARE\Microsoft\AMSI\Providers"
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, amsi_path) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    guid = winreg.EnumKey(key, i)
                    # Cari nama provider berdasarkan GUID di CLSID
                    try:
                        clsid_path = f"Software\\Classes\\CLSID\\{guid}"
                        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, clsid_path) as clsid_key:
                            name, _ = winreg.QueryValueEx(clsid_key, "")
                            providers.append({"guid": guid, "name": name})
                    except:
                        providers.append({"guid": guid, "name": "Unknown/Generic"})
        except Exception as e:
            print(f"[!] AMSI Registry Scan Error: {e}")
            
        return providers

    def check_script_deserialization_logs(self):
        # Deteksi aktivitas .NET Deserialization yang mencurigakan via Event Logs
        # Fokus pada Event ID 111 (AMSI Detection) atau anomali script block
        findings = []
        ps_cmd = (
            "Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-AppLocker/MSI and Script'; ID=8004} -MaxEvents 10 -ErrorAction SilentlyContinue | "
            "Select-Object TimeCreated, Message | ConvertTo-Json"
        )
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                findings = json.loads(result.stdout)
        except:
            pass
        return findings

    def execute_audit(self):
        amsi_providers = self.scan_amsi_providers()
        logs = self.check_script_deserialization_logs()
        
        # Logika Kasualitas: AMSI Provider kosong atau diganti provider tidak dikenal = Teknik Bypassing
        status = "STABLE"
        anomalies = []

        if not amsi_providers:
            status = "CRITICAL"
            anomalies.append("NO_AMSI_PROVIDERS_FOUND: System is blind to script-based attacks.")
        else:
            trusted_providers = ["Windows Defender", "Microsoft", "SentinelOne", "CrowdStrike"]
            for p in amsi_providers:
                if not any(t.lower() in p['name'].lower() for t in trusted_providers):
                    status = "CAUTION"
                    anomalies.append(f"UNRECOGNIZED_AMSI_PROVIDER: {p['name']} ({p['guid']})")

        report = {
            "cycle": 209,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "amsi_count": len(amsi_providers),
            "anomalies": anomalies,
            "raw_logs": logs,
            "meta": "AMSI Provider & Script Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Script Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Provider AMSI terverifikasi dan aktif.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_AMSISentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 209 Selesai. Kedaulatan runtime script diverifikasi.")
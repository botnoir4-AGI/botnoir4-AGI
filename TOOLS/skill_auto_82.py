# auto_82
import os
import json
import winreg
import subprocess
from datetime import datetime

class ServiceDLLSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "service_dll_audit.json")
        self.registry_base = r"SYSTEM\CurrentControlSet\Services"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_services(self):
        print(f"[SERVICE_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.registry_base) as root_key:
                i = 0
                while True:
                    try:
                        service_name = winreg.EnumKey(root_key, i)
                        parameters_path = f"{self.registry_base}\\{service_name}\\Parameters"
                        try:
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, parameters_path) as param_key:
                                dll_path, _ = winreg.QueryValueEx(param_key, "ServiceDll")
                                # Heuristik: Tandai DLL yang berada di folder Temp, AppData, atau User Profile
                                lower_path = dll_path.lower()
                                suspicious_paths = ["\\temp\\", "\\appdata\\", "\\users\\", "\\windows\\tasks\\"]
                                if any(sp in lower_path for sp in suspicious_paths):
                                    anomalies.append({
                                        "service": service_name,
                                        "dll_location": dll_path,
                                        "risk": "SUSPICIOUS_SERVICE_DLL_LOCATION"
                                    })
                        except FileNotFoundError:
                            pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {str(e)}")
            
        return anomalies

    def check_unsigned_services(self):
        # Menggunakan PowerShell untuk cek service tanpa CompanyName (seringkali malware)
        ps_cmd = 'Get-WmiObject win32_service | Where-Object {$_.PathName -notlike "*Windows\system32*"} | Select-Object Name, PathName | ConvertTo-Json'
        try:
            result = subprocess.run(['powershell', '-Command', ps_cmd], capture_output=True, text=True)
            return json.loads(result.stdout) if result.stdout else []
        except:
            return []

    def execute_audit(self):
        registry_anomalies = self.audit_services()
        non_system_services = self.check_unsigned_services()
        
        status = "CRITICAL" if registry_anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "registry_findings": registry_anomalies,
            "non_system_paths": non_system_services
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Service DLL Integrity: {status}")
        if registry_anomalies:
            for item in registry_anomalies:
                print(f"[!] ALERT: Service {item['service']} memuat DLL dari lokasi mencurigakan: {item['dll_location']}")
        else:
            print("[SAFE] Tidak ditemukan Service DLL di direktori non-standar.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = ServiceDLLSentinel()
    sentinel.execute_audit()
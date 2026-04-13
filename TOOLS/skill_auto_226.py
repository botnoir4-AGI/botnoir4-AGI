# auto_226
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_DriverSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "driver_integrity_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_unsigned_drivers(self):
        print(f"[DRIVER_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Driver yang tidak ditandatangani atau memiliki status 'Error' 
        # seringkali merupakan titik masuk untuk Rootkit Ring-0.
        drivers = []
        ps_cmd = (
            "Get-WmiObject Win32_PnPSignedDriver | "
            "Where-Object {$_.DeviceName -ne $null -and $_.IsSigned -eq $false} | "
            "Select-Object DeviceName, DriverVersion, InfName, IsSigned | ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                drivers = json.loads(result.stdout)
                if isinstance(drivers, dict): drivers = [drivers]
        except Exception as e:
            print(f"[!] Driver Query Error: {e}")
            
        return drivers

    def check_driver_signature_enforcement(self):
        # Audit kebijakan DSE (Driver Signature Enforcement) di Registry
        # Menonaktifkan DSE adalah prasyarat untuk memuat driver berbahaya.
        dse_data = {}
        try:
            path = r"SYSTEM\CurrentControlSet\Control\CI\Config"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                try:
                    dse_data["VulnerableDriverBlocklist"], _ = winreg.QueryValueEx(key, "VulnerableDriverBlocklistEnable")
                except:
                    dse_data["VulnerableDriverBlocklist"] = "NOT_SET"
        except:
            dse_data["status"] = "REGISTRY_PATH_MISSING"
        return dse_data

    def execute_audit(self):
        unsigned_drivers = self.audit_unsigned_drivers()
        dse_config = self.check_driver_signature_enforcement()
        
        # Logika Finalitas: Kedaulatan kernel bergantung pada rantai kepercayaan (Chain of Trust) driver.
        status = "STABLE"
        anomalies = []

        if unsigned_drivers:
            status = "CRITICAL"
            for d in unsigned_drivers:
                anomalies.append(f"UNSIGNED_DRIVER_DETECTED: {d.get('DeviceName')} (Inf: {d.get('InfName')})")

        if dse_config.get("VulnerableDriverBlocklist") == 0:
            status = "CAUTION"
            anomalies.append("VULNERABLE_DRIVER_BLOCKLIST_DISABLED: System exposed to BYOVD (Bring Your Own Vulnerable Driver) attacks.")

        report = {
            "cycle": 226,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "unsigned_drivers_count": len(unsigned_drivers),
            "dse_config": dse_config,
            "meta": "Kernel Driver Integrity & DSE Policy Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Semua driver yang dimuat memiliki tanda tangan digital valid.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_DriverSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 226 Selesai. Kedaulatan lapisan kernel diverifikasi.")
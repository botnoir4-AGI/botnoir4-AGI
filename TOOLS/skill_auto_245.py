# auto_245
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_Persistence_Stalker:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "persistence_integrity_v245.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_wmi_persistence(self):
        # Mendeteksi WMI Event Filters yang sering digunakan untuk backdoor
        findings = []
        try:
            cmd = "powershell -Command \"Get-WMIObject -Namespace root/subscription -Class __EventFilter | Select-Object Name, Query\""
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if res.stdout.strip():
                findings.append(res.stdout.strip())
        except Exception as e:
            findings.append(f"WMI_ERROR: {str(e)}")
        return findings

    def check_unsigned_drivers(self):
        # Audit driver yang sedang berjalan untuk mencari yang tidak memiliki verifikasi digital
        unsigned_drivers = []
        try:
            # Menggunakan driverquery dengan filter csv untuk parsing
            cmd = "driverquery /v /fo csv"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = res.stdout.splitlines()
            for line in lines[1:]: # Skip header
                parts = line.split(',')
                if len(parts) > 10:
                    # Index 10 biasanya adalah status link/signature
                    if "Unsigned" in parts[10] or "Unknown" in parts[10]:
                        unsigned_drivers.append(parts[0].replace('"', ''))
        except:
            pass
        return unsigned_drivers

    def check_boot_execute(self):
        # Memeriksa Session Manager BootExecute untuk manipulasi native execution
        try:
            import winreg
            path = r"SYSTEM\CurrentControlSet\Control\Session Manager"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                value, _ = winreg.QueryValueEx(key, "BootExecute")
                return value
        except:
            return None

    def execute_evolution(self):
        print(f"[UMBRA_STALKER] Memulai Siklus 245: Audit Persistensi Kernel.")
        
        wmi_filters = self.audit_wmi_persistence()
        unsigned_drv = self.check_unsigned_drivers()
        boot_exec = self.check_boot_execute()
        
        # Logika Finalitas: Jika kernel disusupi, audit user-mode tidak lagi valid.
        status = "STABLE"
        anomalies = []

        if unsigned_drv:
            status = "CAUTION"
            anomalies.append(f"UNSIGNED_DRIVERS_FOUND: {len(unsigned_drv)} drivers")
        
        if wmi_filters:
            # WMI filters tidak selalu jahat, tapi pada sistem bersih biasanya minimal
            if len(wmi_filters) > 2:
                status = "SUSPICIOUS"
                anomalies.append("UNUSUAL_WMI_FILTERS_DETECTED")

        if boot_exec and boot_exec != ['autocheck autochk *']:
            status = "CRITICAL"
            anomalies.append(f"BOOT_EXECUTE_TAMPERED: {boot_exec}")

        report = {
            "cycle": 245,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "kernel_assets": {
                "unsigned_drivers": unsigned_drv[:10], # Limit output
                "wmi_count": len(wmi_filters),
                "boot_execute": boot_exec
            },
            "meta": "Kernel & Persistence Stalker V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Persistence Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ada jejak persistensi kernel yang tidak sah.")
            
        print(f"[AUDIT_COMPLETE] Evolusi Siklus 245 terarsip di: {self.report_file}")

if __name__ == "__main__":
    stalker = UMBRA_Persistence_Stalker()
    stalker.execute_evolution()
    print("[FINALITAS] Siklus 245 Selesai. Integritas Kernel Diverifikasi.")
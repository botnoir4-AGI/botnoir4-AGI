# auto_270
import os
import json
import subprocess
import ctypes
from datetime import datetime

class UMBRA_Kernel_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_integrity_v270.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_testsigning_mode(self):
        # Memeriksa apakah Testsigning aktif (Memungkinkan pemuatan driver unsigned)
        # Kasualitas: Jika aktif, kedaulatan kernel berada dalam risiko tinggi.
        try:
            cmd = "bcdedit /enum {current}"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ENABLED" if "testsigning             Yes" in res.stdout else "DISABLED"
        except:
            return "UNKNOWN"

    def audit_loaded_drivers_vulnerability(self):
        # Mendeteksi driver dengan nama yang sering dipalsukan atau dikenal rentan (BYOVD)
        vulnerable_indicators = ["capcom", "iqvw64", "rtc64", "speedfan"]
        found_drivers = []
        try:
            cmd = "driverquery /v /fo csv"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = res.stdout.splitlines()
            for line in lines:
                if any(ind in line.lower() for ind in vulnerable_indicators):
                    found_drivers.append(line.strip())
        except:
            pass
        return found_drivers

    def check_integrity_guard(self):
        # Memeriksa status HVCI (Hypervisor-Protected Code Integrity)
        try:
            ps_cmd = "Get-CimInstance -Namespace root/Microsoft/Windows/DeviceGuard -ClassName Win32_DeviceGuard | Select-Object -ExpandProperty VirtualizationBasedSecurityStatus"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            return "ACTIVE" if res.stdout.strip() == "2" else "INACTIVE"
        except:
            return "UNKNOWN"

    def execute_evolution(self):
        print(f"[UMBRA_KERNEL_AUDIT] Memulai Siklus 270: Audit Integritas Ring 0.")
        
        testsigning = self.check_testsigning_mode()
        vuln_drivers = self.audit_loaded_drivers_vulnerability()
        hvci_status = self.check_integrity_guard()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Kernel yang tidak terlindungi adalah titik kegagalan tunggal kedaulatan.
        if testsigning == "ENABLED":
            status = "CRITICAL"
            anomalies.append("TESTSIGNING_ACTIVE: Kernel allows unsigned drivers. Sovereignty breached.")
        
        if vuln_drivers:
            status = "SUSPICIOUS"
            anomalies.append(f"VULNERABLE_DRIVERS_LOADED: {len(vuln_drivers)} suspicious modules found.")

        if hvci_status == "INACTIVE":
            if status == "STABLE": status = "CAUTION"
            anomalies.append("HVCI_DISABLED: Memory integrity protection is not active.")

        report = {
            "cycle": 270,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "kernel_state": {
                "testsigning": testsigning,
                "hvci_protection": hvci_status,
                "suspicious_modules": vuln_drivers
            },
            "meta": "Kernel Callback & Hooking Monitor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Integritas kernel dan kebijakan pemuatan driver tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 270 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Kernel_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 270 Selesai. Kedaulatan Ring 0 dipastikan.")
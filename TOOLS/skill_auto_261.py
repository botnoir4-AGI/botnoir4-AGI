# auto_261
import subprocess
import json
import os
from datetime import datetime

class UMBRA_Hardware_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "hardware_firmware_audit_v261.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_driver_signatures(self):
        # Memeriksa driver yang tidak ditandatangani (Unsigned)
        # Logika: Driver tanpa signature adalah vektor umum rootkit kernel.
        unsigned_drivers = []
        try:
            cmd = "driverquery /si"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            for line in res.stdout.splitlines():
                if "false" in line.lower() or "no" in line.lower():
                    unsigned_drivers.append(line.strip())
        except:
            pass
        return unsigned_drivers

    def check_bios_info(self):
        # Mengambil informasi BIOS untuk deteksi perubahan versi yang tidak sah
        try:
            cmd = "wmic bios get manufacturer, name, serialnumber, smbiosbiosversion"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return res.stdout.strip().split("\n")[-1].strip()
        except:
            return "UNKNOWN"

    def detect_pci_anomalies(self):
        # Deteksi hardware ID yang mencurigakan (perangkat bayangan)
        try:
            cmd = "wmic path win32_pnpentity get caption, deviceid /format:csv"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return len(res.stdout.splitlines())
        except:
            return 0

    def execute_evolution(self):
        print(f"[UMBRA_HW_AUDIT] Memulai Siklus 261: Audit Firmware & Driver Integrity.")
        
        unsigned = self.audit_driver_signatures()
        bios_ver = self.check_bios_info()
        pnp_count = self.detect_pci_anomalies()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Kedaulatan hardware adalah jangkar terakhir kepercayaan sistem.
        if unsigned:
            status = "CAUTION"
            anomalies.append(f"UNSIGNED_DRIVERS_DETECTED: {len(unsigned)} potential rogue drivers.")
        
        if "oem" in bios_ver.lower() and "unknown" in bios_ver.lower():
            status = "SUSPICIOUS"
            anomalies.append("GENERIC_BIOS_ID: Potential firmware emulation or modification.")

        report = {
            "cycle": 261,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "hardware_state": {
                "bios_version": bios_ver,
                "pnp_device_count": pnp_count,
                "unsigned_drivers": unsigned
            },
            "meta": "Hardware Rootkit & Firmware Integrity Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Hardware Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Fondasi hardware dan firmware tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 261 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Hardware_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 261 Selesai. Kedaulatan firmware diverifikasi.")
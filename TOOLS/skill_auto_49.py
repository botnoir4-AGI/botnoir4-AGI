# auto_49
import subprocess
import json
import os
from datetime import datetime

class FirmwareIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "firmware_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_uefi_secure_boot_state(self):
        print(f"[FIRMWARE_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PowerShell untuk memeriksa status Secure Boot
            # Status False pada mesin yang seharusnya Secure dapat mengindikasikan kompromi firmware
            cmd = 'powershell -Command "Confirm-SecureBootUEFI"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_SECURE_BOOT: {str(e)}"

    def get_smbios_data(self):
        try:
            # Mengambil informasi BIOS melalui WMIC untuk deteksi versi/vendor yang tidak umum
            cmd = 'wmic bios get manufacturer, smbiosbiosversion, version /format:csv'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_SMBIOS: {str(e)}"

    def analyze_firmware(self, sb_state, smbios_raw):
        anomalies = []
        
        # Heuristik: Jika Secure Boot tidak aktif pada hardware modern
        if sb_state.lower() == "false":
            anomalies.append({
                "component": "SECURE_BOOT",
                "status": "DISABLED",
                "risk": "HIGH_BOOT_HIJACK_RISK"
            })
            
        # Deteksi string vendor mencurigakan atau kosong
        if "Unknown" in smbios_raw or len(smbios_raw) < 10:
             anomalies.append({
                "component": "SMBIOS_INFO",
                "status": "INCOMPLETE_OR_GENERIC",
                "risk": "POTENTIAL_VIRTUALIZATION_OR_SPOOFING"
            })
            
        return anomalies

    def execute_audit(self):
        sb_state = self.get_uefi_secure_boot_state()
        smbios_data = self.get_smbios_data()
        
        threats = self.analyze_firmware(sb_state, smbios_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "secure_boot_enabled": sb_state,
            "smbios_snapshot": smbios_data,
            "anomalies": threats
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Firmware Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: {t['component']} menunjukkan status: {t['status']}")
        else:
            print("[SAFE] Konfigurasi UEFI/BIOS dalam parameter kedaulatan.")

        print(f"[AUDIT_COMPLETE] Report disimpan di {self.log_file}")

if __name__ == "__main__":
    sentinel = FirmwareIntegritySentinel()
    sentinel.execute_audit()
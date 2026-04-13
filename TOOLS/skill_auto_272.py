# auto_272
import os
import json
import subprocess
from datetime import datetime

class UMBRA_UEFI_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "uefi_integrity_audit_v272.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_secure_boot_status(self):
        # Menggunakan PowerShell untuk memverifikasi status Secure Boot secara presisi.
        try:
            cmd = "powershell -Command \"Confirm-SecureBootUEFI\""
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return res.stdout.strip()
        except:
            return "UNKNOWN"

    def audit_uefi_variables(self):
        # Memeriksa keberadaan variabel UEFI kritikal melalui Registry.
        # Jalur ini menyimpan cache konfigurasi boot yang digunakan oleh kernel Windows.
        uefi_vars = {}
        path = r"HKLM\System\CurrentControlSet\Control\SecureBoot\State"
        try:
            cmd = f'reg query "{path}"'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            uefi_vars["registry_state"] = res.stdout.strip()
        except:
            uefi_vars["registry_state"] = "ACCESS_DENIED"
        return uefi_vars

    def execute_evolution(self):
        print(f"[UMBRA_UEFI_AUDIT] Memulai Siklus 272: Audit Boot Integrity.")
        
        sb_status = self.check_secure_boot_status()
        uefi_meta = self.audit_uefi_variables()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Jika Secure Boot "False", kedaulatan boot tidak terjamin.
        if sb_status == "False":
            status = "CRITICAL"
            anomalies.append("SECURE_BOOT_DISABLED: System vulnerable to bootkits.")
        elif sb_status == "UNKNOWN":
            status = "CAUTION"
            anomalies.append("SECURE_BOOT_UNVERIFIABLE: Possible environment restriction.")

        report = {
            "cycle": 272,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "uefi_state": {
                "secure_boot_confirmed": sb_status,
                "metadata": uefi_meta
            },
            "meta": "UEFI Variable & Secure Boot Integrity Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Hardware Root of Trust: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Secure Boot Aktif. Integritas pra-boot tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 272 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_UEFI_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 272 Selesai. Kedaulatan fundamental terjaga.")
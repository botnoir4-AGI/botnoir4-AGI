# auto_158
import subprocess
import json
import os
from datetime import datetime

class UEFIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "uefi_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_uefi_vars(self):
        print(f"[UEFI_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan PowerShell untuk memeriksa status Secure Boot dan Boot Configuration
        ps_cmd = (
            "Get-SecureBootUEFI -Name SetupMode; "
            "Get-WmiObject -Namespace root\\directory\\ldap -Class MSFT_UEFIVariable -ErrorAction SilentlyContinue; "
            "bcdedit /enum firmware"
        )
        
        try:
            # Audit entri Bootloader melalui bcdedit
            result = subprocess.run(["bcdedit", "/enum", "firmware"], capture_output=True, text=True)
            output = result.stdout
            
            # Heuristik: Mencari path yang tidak lazim atau biner EFI di luar direktori Microsoft/OEM
            suspicious_paths = [".efi", "temp", "bootx64.efi"]
            for path in suspicious_paths:
                if path in output.lower() and "microsoft" not in output.lower():
                    findings.append({
                        "target": "BOOT_MANAGER_ENTRIES",
                        "detail": f"Suspicious EFI path detected: {path}",
                        "risk": "CRITICAL_UEFI_ROOTKIT_POTENTIAL"
                    })

            # Periksa status Secure Boot (Basic Check)
            sb_check = subprocess.run(["powershell", "-Command", "Confirm-SecureBootUEFI"], capture_output=True, text=True)
            if "False" in sb_check.stdout:
                findings.append({
                    "target": "SECURE_BOOT",
                    "status": "DISABLED",
                    "risk": "HIGH_SYSTEM_VULNERABILITY"
                })

        except Exception as e:
            print(f"[!] UEFI Audit Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.audit_uefi_vars()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Firmware & EFI Bootloader Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Hardware-Level Persistence: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Anomali Firmware: {a['target']} -> {a['detail'] if 'detail' in a else a['status']}")
        else:
            print("[SAFE] Konfigurasi UEFI dan Secure Boot terlihat konsisten.")

        print(f"[AUDIT_COMPLETE] Result logged: {self.log_file}")

if __name__ == "__main__":
    sentinel = UEFIAuditor()
    sentinel.execute_audit()
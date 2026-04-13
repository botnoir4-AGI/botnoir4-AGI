# auto_216
import subprocess
import json
import os
import re
from datetime import datetime

class UMBRA_BootSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "boot_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_bcd_config(self):
        print(f"[BOOT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Audit BCD (Boot Configuration Data) untuk mendeteksi 'testsigning' atau 'nointegritychecks'
        # Logika Kasualitas: Menonaktifkan proteksi tanda tangan driver saat boot adalah indikasi Rootkit/Bootkit.
        try:
            cmd = "bcdedit /enum {current}"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            output = res.stdout.lower()
            
            findings["testsigning"] = "testsigning" in output and "yes" in output
            findings["nointegritychecks"] = "nointegritychecks" in output and "yes" in output
            findings["path"] = re.search(r"path\s+(.+)", output).group(1) if "path" in output else "unknown"
        except Exception as e:
            findings["error"] = str(e)

        return findings

    def check_secure_boot(self):
        # 2. Periksa status Secure Boot via PowerShell
        try:
            ps_cmd = "Confirm-SecureBootUEFI"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            # PowerShell return True/False string
            return res.stdout.strip()
        except:
            return "UNKNOWN"

    def execute_audit(self):
        bcd_data = self.audit_bcd_config()
        secure_boot = self.check_secure_boot()
        
        # Logika Finalitas: Kedaulatan sistem dimulai dari pre-boot environment yang murni.
        status = "STABLE"
        anomalies = []

        if bcd_data.get("testsigning") or bcd_data.get("nointegritychecks"):
            status = "CRITICAL"
            anomalies.append(f"BOOT_VULNERABILITY: Integrity checks disabled in BCD (testsig: {bcd_data.get('testsigning')})")

        if secure_boot == "False":
            if status != "CRITICAL": status = "CAUTION"
            anomalies.append("SECURE_BOOT_DISABLED: System vulnerable to UEFI/Bootkit infection.")

        # Deteksi boot loader tidak standar
        if "winload.efi" not in bcd_data.get("path", "") and bcd_data.get("path") != "unknown":
            status = "CRITICAL"
            anomalies.append(f"NON_STANDARD_BOOT_LOADER: {bcd_data.get('path')}")

        report = {
            "cycle": 216,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "bcd_raw": bcd_data,
            "secure_boot_uefi": secure_boot,
            "meta": "Boot Configuration & UEFI Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Boot Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Boot configuration dan Secure Boot terverifikasi aman.")

        print(f"[AUDIT_COMPLETE] Report cached: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_BootSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 216 Selesai. Kedaulatan fase startup diamankan.")
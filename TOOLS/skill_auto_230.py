# auto_230
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_KernelIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_ci_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_code_integrity_policy(self):
        print(f"[KERNEL_CI_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Memeriksa apakah Code Integrity (CI) dikonfigurasi untuk mengizinkan 
        # test-signing atau menonaktifkan blokir driver rentan yang memungkinkan injeksi Ring-0.
        findings = {}
        
        ci_paths = {
            "UMCI_Enabled": (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\CI\Policy", "VerifiedAndReputablePolicyState"),
            "DSE_Status": (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\CI\Config", "VulnerableDriverBlocklistEnable"),
            "TestSigning": (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\CI", "DebugFlags")
        }

        for key, (hive, path, value_name) in ci_paths.items():
            try:
                with winreg.OpenKey(hive, path) as reg_key:
                    val, _ = winreg.QueryValueEx(reg_key, value_name)
                    findings[key] = val
            except WindowsError:
                findings[key] = "DEFAULT_OR_NOT_DEFINED"
        
        return findings

    def check_ci_dll_tampering(self):
        # Memeriksa integritas CI.dll di System32 (target utama untuk bypass DSE)
        ci_path = r"C:\Windows\System32\CI.dll"
        integrity = {"exists": os.path.exists(ci_path)}
        if integrity["exists"]:
            integrity["size"] = os.path.getsize(ci_path)
            # Logika Finalitas: Perubahan mendadak pada ukuran/timestamp CI.dll mengindikasikan patching kernel.
            integrity["modified"] = os.path.getmtime(ci_path)
        return integrity

    def execute_audit(self):
        ci_data = self.audit_code_integrity_policy()
        dll_status = self.check_ci_dll_tampering()
        
        status = "STABLE"
        anomalies = []

        # Deteksi Test Signing (Indikasi Rootkit/Custom Drivers)
        if ci_data.get("TestSigning") != "DEFAULT_OR_NOT_DEFINED" and ci_data.get("TestSigning") != 0:
            status = "CRITICAL"
            anomalies.append("KERNEL_TEST_SIGNING_ACTIVE: Unsigned drivers can be loaded.")

        if ci_data.get("DSE_Status") == 0:
            status = "CAUTION"
            anomalies.append("VULNERABLE_DRIVER_BLOCKLIST_OFF: System at risk of BYOVD attacks.")

        report = {
            "cycle": 230,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "ci_config": ci_data,
            "dll_integrity": dll_status,
            "meta": "Kernel Code Integrity & DSE Policy Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Code Integrity Policy dan DSE dalam parameter kedaulatan.")

        print(f"[AUDIT_COMPLETE] Report cached: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelIntegritySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 230 Selesai. Kedaulatan biner kernel diamankan.")
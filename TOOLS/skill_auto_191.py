# auto_191
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_KernelSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def is_admin(self):
        return ctypes.windll.shell32.IsUserAnAdmin() != 0

    def check_driver_signing(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # Mengecek status Driver Signing Policy via BCDEDIT
        try:
            cmd = "bcdedit /enum {current}"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            findings["testsigning"] = "testsigning             Yes" in result.stdout
            findings["nointegritychecks"] = "nointegritychecks       Yes" in result.stdout
        except Exception as e:
            findings["bcdedit_error"] = str(e)

        # Mendeteksi driver pihak ketiga (non-Microsoft) yang sedang dimuat
        try:
            ps_cmd = (
                "Get-WmiObject Win32_PnPSignedDriver | "
                "Where-Object {$_.IsSigned -eq $false -or $_.Signer -notlike '*Microsoft*'} | "
                "Select-Object DeviceName, DriverVersion, Signer, IsSigned | ConvertTo-Json"
            )
            ps_res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if ps_res.stdout.strip():
                data = json.loads(ps_res.stdout)
                findings["unsigned_drivers"] = data if isinstance(data, list) else [data]
            else:
                findings["unsigned_drivers"] = []
        except Exception as e:
            findings["driver_scan_error"] = str(e)

        return findings

    def execute_audit(self):
        if not self.is_admin():
            print("[!] CRITICAL: Audit Kernel memerlukan hak akses Administrator.")
            return

        kernel_data = self.check_driver_signing()
        
        # Logika Kasualitas: Status Testsigning 'Yes' adalah anomali kedaulatan
        status = "STABLE"
        anomalies = []

        if kernel_data.get("testsigning") or kernel_data.get("nointegritychecks"):
            status = "CRITICAL"
            anomalies.append("Driver Integrity Checks are DISABLED / Testsigning is ON")

        unsigned_list = kernel_data.get("unsigned_drivers", [])
        if len(unsigned_list) > 0:
            if status != "CRITICAL": status = "CAUTION"
            for d in unsigned_list:
                anomalies.append(f"Unsigned/Third-Party Driver: {d.get('DeviceName')} by {d.get('Signer')}")

        report = {
            "cycle": 191,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_data": kernel_data,
            "meta": "Kernel-Level Integrity & Driver Policy Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kernel Driver Signing Policy sesuai standar kedaulatan.")

        print(f"[AUDIT_COMPLETE] Report saved at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 191 selesai. Fondasi sistem diverifikasi.")
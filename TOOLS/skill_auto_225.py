# auto_225
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_LSASSSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "lsass_protection_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_lsa_protection(self):
        print(f"[LSASS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Audit RunAsPPL (LSA Protection sebagai Protected Process Light)
        # Logika Kasualitas: Tanpa PPL, LSASS rentan terhadap pembacaan memori mentah oleh user admin.
        try:
            path = r"SYSTEM\CurrentControlSet\Control\Lsa"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                try:
                    findings["RunAsPPL"], _ = winreg.QueryValueEx(key, "RunAsPPL")
                except:
                    findings["RunAsPPL"] = 0
        except Exception as e:
            findings["reg_error"] = str(e)

        # 2. Cek status Credential Guard via WMI
        try:
            ps_cmd = "Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\\Microsoft\\Windows\\DeviceGuard | Select-Object -ExpandProperty SecurityServicesRunning | ConvertTo-Json"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["credential_guard_active"] = "1" in res.stdout # 1 = Credential Guard
        except:
            findings["credential_guard_active"] = False

        return findings

    def check_minidump_existence(self):
        # 3. Deteksi file dump LSASS yang tertinggal (Indikasi eksfiltrasi kredensial)
        common_dumps = [r"C:\Windows\Temp\lsass.dmp", r"C:\lsass.dmp", r"C:\Users\Public\lsass.dmp"]
        dumps_found = []
        for d in common_dumps:
            if os.path.exists(d):
                dumps_found.append(d)
        return dumps_found

    def execute_audit(self):
        lsa_data = self.audit_lsa_protection()
        dump_data = self.check_minidump_existence()
        
        # Logika Finalitas: Kedaulatan identitas hancur jika LSASS dapat didump tanpa proteksi.
        status = "STABLE"
        anomalies = []

        if lsa_data.get("RunAsPPL") == 0:
            status = "CAUTION"
            anomalies.append("LSA_PPL_DISABLED: LSASS memory is not protected as a PPL process.")

        if not lsa_data.get("credential_guard_active"):
            if status != "CRITICAL": status = "CAUTION"
            anomalies.append("CREDENTIAL_GUARD_INACTIVE: Hardware-based isolation for secrets is off.")

        if dump_data:
            status = "CRITICAL"
            for d in dump_data:
                anomalies.append(f"LSASS_DUMP_DETECTED: {d} found. Credential theft event likely occurred.")

        report = {
            "cycle": 225,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "lsa_config": lsa_data,
            "residual_dumps": dump_data,
            "meta": "LSASS Protection & Memory Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Identity Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] LSASS diproteksi dan tidak ditemukan sisa dump memori.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_LSASSSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 225 Selesai. Kedaulatan memori kredensial diamankan.")
# auto_213
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_PolicySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "policy_bypass_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_applocker_status(self):
        print(f"[POLICY_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Cek status service AppIDSvc (Application Identity) - Mesin utama AppLocker
        try:
            ps_cmd = "Get-Service AppIDSvc | Select-Object Status, StartType | ConvertTo-Json"
            res_svc = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["applocker_service"] = json.loads(res_svc.stdout) if res_svc.stdout.strip() else "NOT_FOUND"
        except:
            findings["applocker_service"] = "ERROR"

        # 2. Cek apakah ada rule AppLocker yang efektif (via Registry)
        applocker_reg = r"SOFTWARE\Policies\Microsoft\Windows\SrpV2"
        findings["active_rules"] = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, applocker_reg) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    findings["active_rules"].append(winreg.EnumKey(key, i))
        except WindowsError:
            findings["active_rules"] = "NO_RULES_DEFINED"

        return findings

    def check_lolbin_exposure(self):
        # 3. Cek keberadaan LOLBins di folder yang sering dikecualikan (Bypass detection)
        suspicious_paths = [
            r"C:\Windows\System32\Microsoft.Workflow.Compiler.exe",
            r"C:\Windows\System32\mshta.exe",
            r"C:\Windows\System32\installutil.exe"
        ]
        exposure = []
        for path in suspicious_paths:
            if os.path.exists(path):
                exposure.append({"file": path, "status": "PRESENT_POTENTIAL_BYPASS"})
        return exposure

    def execute_audit(self):
        policy_data = self.audit_applocker_status()
        lolbin_data = self.check_lolbin_exposure()
        
        # Logika Kasualitas: AppLocker Nonaktif + LOLBins Tersedia = Jalur Eksekusi Tanpa Hambatan
        status = "STABLE"
        anomalies = []

        svc_status = policy_data.get("applocker_service", {})
        if isinstance(svc_status, dict) and svc_status.get("Status") != 4: # 4 = Running
            status = "CAUTION"
            anomalies.append("APPLOCKER_SERVICE_INACTIVE: No application whitelisting enforced.")

        if policy_data.get("active_rules") == "NO_RULES_DEFINED" and status == "CAUTION":
            status = "CRITICAL"
            anomalies.append("POLICY_VOID: System allows execution of any unsigned binary.")

        if lolbin_data:
            anomalies.append(f"LOLBINS_IDENTIFIED: {len(lolbin_data)} binary(s) capable of policy bypass present.")

        report = {
            "cycle": 213,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_policy": policy_data,
            "lolbins": lolbin_data,
            "meta": "AppLocker & SRP Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Policy Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan pembatasan aplikasi aktif dan konsisten.")

        print(f"[AUDIT_COMPLETE] Report archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_PolicySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 213 Selesai. Kedaulatan eksekusi biner dikukuhkan.")
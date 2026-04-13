# auto_231
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_PolicySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "policy_bypass_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_applocker_status(self):
        print(f"[POLICY_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: AppLocker yang dikonfigurasi 'Audit Only' atau tidak berjalan 
        # memungkinkan eksekusi payload di direktori user-writable (Temp/Downloads).
        findings = {}
        
        try:
            # Check AppIDSvc (Application Identity service) - required for AppLocker
            svc_cmd = "Get-Service AppIDSvc | Select-Object Status, StartType | ConvertTo-Json"
            svc_res = subprocess.run(["powershell", "-Command", svc_cmd], capture_output=True, text=True, shell=True)
            findings["appidsvc_status"] = json.loads(svc_res.stdout) if svc_res.stdout.strip() else "NOT_FOUND"

            # Check effective AppLocker Policy
            policy_cmd = "Get-AppLockerPolicy -Effective | Select-Object -ExpandProperty RuleCollections | Select-Object Extension, EnforcementMode | ConvertTo-Json"
            policy_res = subprocess.run(["powershell", "-Command", policy_cmd], capture_output=True, text=True, shell=True)
            findings["effective_policy"] = json.loads(policy_res.stdout) if policy_res.stdout.strip() else "NO_POLICY_APPLIED"
        except Exception as e:
            findings["error"] = str(e)
            
        return findings

    def check_writable_exec_paths(self):
        # Deteksi kerentanan 'Living off the Land': Folder sistem yang writable oleh user biasa
        # Sering digunakan untuk bypass SRP/AppLocker via DLL Side-loading.
        vulnerable_paths = [
            r"C:\Windows\Tasks",
            r"C:\Windows\Registration\CRMLog",
            r"C:\Windows\System32\Microsoft\Crypto\RSA\MachineKeys",
            r"C:\Windows\System32\spool\drivers\color"
        ]
        path_status = []
        for path in vulnerable_paths:
            if os.path.exists(path):
                # Check if writable (simplified check)
                is_writable = os.access(path, os.W_OK)
                path_status.append({"path": path, "writable": is_writable})
        return path_status

    def execute_audit(self):
        applocker_data = self.audit_applocker_status()
        writable_data = self.check_writable_exec_paths()
        
        # Logika Finalitas: Kedaulatan eksekusi bergantung pada restriksi path yang absolut.
        status = "STABLE"
        anomalies = []

        if applocker_data.get("appidsvc_status", {}).get("Status") != 4:
            status = "CAUTION"
            anomalies.append("APPIDSVC_NOT_RUNNING: AppLocker enforcement is inactive.")

        if "AuditOnly" in str(applocker_data.get("effective_policy", "")):
            status = "CAUTION"
            anomalies.append("APPLOCKER_AUDIT_MODE: Blocking is not enforced, execution is allowed but logged.")

        for p in writable_data:
            if p["writable"]:
                status = "CRITICAL"
                anomalies.append(f"WRITABLE_SYSTEM_PATH: {p['path']} is user-writable (Bypass Vector).")

        report = {
            "cycle": 231,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "applocker_config": applocker_data,
            "path_vulnerabilities": writable_data,
            "meta": "AppLocker Enforcement & Writable Path Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Execution Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan AppLocker aktif dan tidak ditemukan jalur bypass kritikal.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_PolicySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 231 Selesai. Kedaulatan atas kontrol eksekusi biner dikukuhkan.")
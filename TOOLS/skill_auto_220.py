# auto_220
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_PowerShellSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "powershell_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_logging_policies(self):
        print(f"[POWERSHELL_AUDIT_INIT] {datetime.now().isoformat()}")
        policies = {}
        
        # Jalur registry untuk kebijakan logging PowerShell (Group Policy)
        # Logika Kasualitas: Mematikan logging adalah langkah pertama serangan fileless/living-off-the-land.
        paths = {
            "ScriptBlockLogging": r"SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging",
            "Transcription": r"SOFTWARE\Policies\Microsoft\Windows\PowerShell\Transcription",
            "ModuleLogging": r"SOFTWARE\Policies\Microsoft\Windows\PowerShell\ModuleLogging"
        }
        
        for name, path in paths.items():
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    val, _ = winreg.QueryValueEx(key, "EnableScriptBlockLogging" if "Block" in name else "EnableTranscription")
                    policies[name] = val
            except WindowsError:
                policies[name] = 0 # Disabled or Not Configured

        return policies

    def check_version_downgrade(self):
        # Deteksi keberadaan PowerShell v2 (Sering digunakan untuk bypass AMSI/Logging)
        is_v2_present = os.path.exists(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
        # Catatan: v1.0 folder sebenarnya digunakan oleh v2 sampai v5.1. 
        # Cek fitur optional via dism
        try:
            cmd = "dism /online /get-featureinfo /featurename:MicrosoftWindowsPowerShellV2"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "Enabled" in res.stdout
        except:
            return "UNKNOWN"

    def execute_audit(self):
        logging_data = self.audit_logging_policies()
        v2_status = self.check_version_downgrade()
        
        # Logika Finalitas: Tanpa audit trail, kedaulatan atas eksekusi script hilang.
        status = "STABLE"
        anomalies = []

        if logging_data.get("ScriptBlockLogging") == 0:
            status = "CAUTION"
            anomalies.append("POWERSHELL_SCRIPTBLOCK_LOGGING_DISABLED: Invisible script execution possible.")

        if v2_status is True:
            status = "CRITICAL"
            anomalies.append("POWERSHELL_V2_ENABLED: Potential AMSI bypass via version downgrade attack.")

        report = {
            "cycle": 220,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "logging_config": logging_data,
            "v2_downgrade_risk": v2_status,
            "anomalies": anomalies,
            "meta": "PowerShell Execution & Logging Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Scripting Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan logging PowerShell aktif dan risiko downgrade minimal.")

        print(f"[AUDIT_COMPLETE] Report archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_PowerShellSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 220 Selesai. Kedaulatan atas runtime automasi dikukuhkan.")
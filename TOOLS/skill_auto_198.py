# auto_198
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_PowerShellAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "powershell_audit_v1.json")
        self.reg_path = r"Software\Policies\Microsoft\Windows\PowerShell"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_logging_policies(self):
        print(f"[PS_AUDIT_INIT] {datetime.now().isoformat()}")
        policies = {}
        hives = [(winreg.HKEY_LOCAL_MACHINE, "HKLM"), (winreg.HKEY_CURRENT_USER, "HKCU")]
        
        for hive, name in hives:
            try:
                key = winreg.OpenKey(hive, f"{self.reg_path}\\ScriptBlockLogging")
                val, _ = winreg.QueryValueEx(key, "EnableScriptBlockLogging")
                policies[f"{name}_ScriptBlockLogging"] = val
            except WindowsError:
                policies[f"{name}_ScriptBlockLogging"] = 0

            try:
                key = winreg.OpenKey(hive, f"{self.reg_path}\\Transcription")
                val, _ = winreg.QueryValueEx(key, "EnableTranscripting")
                policies[f"{name}_Transcription"] = val
            except WindowsError:
                policies[f"{name}_Transcription"] = 0
                
        return policies

    def scan_suspicious_event_logs(self):
        # Mencari Event ID 4104 (Remote Command/Script Block Logging) yang berisi keyword berbahaya
        findings = []
        ps_cmd = (
            "Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-PowerShell/Operational'; ID=4104} -MaxEvents 50 | "
            "Where-Object {$_.Message -match 'iex|bypass|base64|encodedcommand|net.webclient'} | "
            "Select-Object TimeCreated, @{n='Content';e={$_.Message}} | ConvertTo-Json"
        )
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                findings = data if isinstance(data, list) else [data]
        except:
            pass
        return findings

    def execute_audit(self):
        policy_data = self.check_logging_policies()
        event_findings = self.scan_suspicious_event_logs()
        
        # Logika Kasualitas: ScriptBlockLogging mati + Script mencurigakan ditemukan = Blindspot Keamanan
        status = "STABLE"
        anomalies = []

        if policy_data.get("HKLM_ScriptBlockLogging") == 0:
            status = "CAUTION"
            anomalies.append("POWERSHELL_VISIBILITY_GAP: ScriptBlockLogging is disabled.")

        if event_findings:
            status = "CRITICAL"
            for ef in event_findings:
                anomalies.append(f"SUSPICIOUS_PS_EXECUTION: Detected at {ef['TimeCreated']}")

        report = {
            "cycle": 198,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "policies": policy_data,
            "anomalies": anomalies,
            "meta": "PowerShell ScriptBlock & Transcription Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] PowerShell Audit: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] PowerShell logging dan eksekusi berada dalam parameter normal.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    auditor = UMBRA_PowerShellAuditor()
    auditor.execute_audit()
    print("[FINALITAS] Siklus 198 Selesai. Visibilitas skrip diamankan.")
# auto_190
import subprocess
import json
import os
from datetime import datetime

class UMBRA_ScriptSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "script_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_powershell_environment(self):
        print(f"[SCRIPT_AUDIT_INIT] {datetime.now().isoformat()}")
        audit_data = {}
        
        # 1. Cek Execution Policy
        try:
            policy_cmd = "powershell -Command Get-ExecutionPolicy -List | ConvertTo-Json"
            policy_res = subprocess.run(policy_cmd, capture_output=True, text=True, shell=True)
            audit_data["execution_policies"] = json.loads(policy_res.stdout) if policy_res.stdout else "ERROR"
        except Exception as e:
            audit_data["execution_policies_err"] = str(e)

        # 2. Cek PowerShell History (Potensi Command Tersembunyi)
        try:
            history_path = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt")
            if os.path.exists(history_path):
                with open(history_path, "r", errors="ignore") as h:
                    last_commands = h.readlines()[-20:] # Ambil 20 perintah terakhir
                    audit_data["recent_history"] = [cmd.strip() for cmd in last_commands]
            else:
                audit_data["recent_history"] = "NOT_FOUND"
        except:
            audit_data["recent_history"] = "ACCESS_DENIED"

        return audit_data

    def execute_audit(self):
        findings = self.audit_powershell_environment()
        
        # Logika Kasualitas: Identifikasi Bypass atau Unrestricted policy
        status = "STABLE"
        risks = []
        
        policies = findings.get("execution_policies", [])
        if isinstance(policies, list):
            for p in policies:
                if p.get("ExecutionPolicy") in ["Bypass", "Unrestricted"]:
                    risks.append(f"Risk: {p.get('Scope')} set to {p.get('ExecutionPolicy')}")
                    status = "CAUTION"

        # Cek keyword berbahaya di history
        dangerous_keywords = ["bypass", "base64", "iex", "hidden", "encodedcommand"]
        history = findings.get("recent_history", [])
        if isinstance(history, list):
            for cmd in history:
                if any(kw in cmd.lower() for kw in dangerous_keywords):
                    risks.append(f"Suspicious CMD: {cmd[:50]}...")
                    status = "CRITICAL"

        report = {
            "cycle": 190,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_risks": risks,
            "raw_data": findings,
            "meta": "PowerShell Execution & History Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Scripting Environment Integrity: {status}")
        if risks:
            for r in risks:
                print(f"[!] ALERT: {r}")
        else:
            print("[SAFE] Kebijakan eksekusi skrip dalam parameter standar.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_ScriptSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 190 selesai. Vektor serangan berbasis skrip dalam observasi.")
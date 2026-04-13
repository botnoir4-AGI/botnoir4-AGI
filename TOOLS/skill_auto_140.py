# auto_140
import os
import json
import winreg
import subprocess
from datetime import datetime

class EDRIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "edr_bypass_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_amsi_etw_status(self):
        print(f"[EDR_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Check ETW Microsoft-Windows-Threat-Intelligence provider status
        # Jika provider ini dimatikan, EDR kehilangan sumber data kernel utama
        try:
            cmd = "logman query providers Microsoft-Windows-Threat-Intelligence"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "not found" in result.stderr.lower():
                findings.append({"target": "ETW_TI", "status": "NOT_FOUND", "risk": "CRITICAL_VISIBILITY_LOSS"})
        except Exception:
            pass

        # 2. Audit Registry for AMSI Disabling (AmsiEnable)
        amsi_reg_path = r"Software\Microsoft\Windows Script\Settings"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, amsi_reg_path) as key:
                val, _ = winreg.QueryValueEx(key, "AmsiEnable")
                if val == 0:
                    findings.append({"target": "REG_AMSI", "status": "DISABLED_VIA_REG", "risk": "HIGH"})
        except FileNotFoundError:
            pass

        # 3. Scan for active PowerShell processes with potential amsi.dll tampering
        # (Heuristic: Checking for suspicious command lines that often precede patching)
        try:
            ps_cmd = "Get-Process powershell, pwsh | Select-Object Id, CommandLine | ConvertTo-Json"
            ps_proc = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if ps_proc.stdout:
                procs = json.loads(ps_proc.stdout)
                if isinstance(procs, dict): procs = [procs]
                for p in procs:
                    cmd_line = str(p.get("CommandLine", "")).lower()
                    if "reflection" in cmd_line and "amsiutils" in cmd_line:
                        findings.append({"target": "PS_MEMORY", "pid": p.get("Id"), "issue": "SUSPICIOUS_AMSI_REFLECTION"})
        except Exception:
            pass

        return findings

    def execute_audit(self):
        anomalies = self.audit_amsi_etw_status()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "AMSI & ETW Blindspot Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Security Visibility Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi upaya bypass {a['target']}: {a.get('issue') or a.get('status')}")
        else:
            print("[SAFE] Interface AMSI dan ETW beroperasi normal.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = EDRIntegrityAuditor()
    auditor.execute_audit()
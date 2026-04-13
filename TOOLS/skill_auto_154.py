# auto_154
import winreg
import json
import os
import subprocess
from datetime import datetime

class RDPIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "rdp_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_rdp_config(self):
        print(f"[RDP_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Check for Shadowing without notification
        shadow_path = r"SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, shadow_path) as key:
                val, _ = winreg.QueryValueEx(key, "Shadow")
                if val in [2, 4]: # 2 & 4 allow shadow without user permission
                    findings.append({"target": "RDP_SHADOW", "value": val, "risk": "CRITICAL_UNAUTHORIZED_GUI_MONITORING"})
        except FileNotFoundError:
            pass

        # 2. Check for RDP Wrapper (rfxvmt.dll / termsrv.dll tampering)
        rdp_wrap_path = r"C:\Program Files\RDP Wrapper"
        if os.path.exists(rdp_wrap_path):
            findings.append({"target": "RDP_WRAPPER", "status": "DETECTED", "risk": "HIGH_UNOFFICIAL_MULTI_SESSION"})

        # 3. Check for Terminal Services status via netstat
        try:
            net_check = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
            if ":3389" in net_check.stdout:
                findings.append({"target": "RDP_PORT_3389", "status": "LISTENING"})
        except Exception:
            pass

        return findings

    def execute_audit(self):
        anomalies = self.audit_rdp_config()
        # Filter findings that have a risk associated
        critical_findings = [f for f in anomalies if "risk" in f]
        status = "CRITICAL" if critical_findings else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Remote Desktop Protocol Security Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] RDP Subsystem Integrity: {status}")
        for f in anomalies:
            msg = f.get("risk") or f.get("status")
            print(f"[*] {f['target']}: {msg}")

        if status == "STABLE":
            print("[SAFE] Tidak ditemukan konfigurasi shadowing ilegal atau wrapper RDP.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = RDPIntegrityAuditor()
    sentinel.execute_audit()
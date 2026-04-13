# auto_263
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_AMSI_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "script_integrity_audit_v263.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_powershell_execution_policy(self):
        # Memeriksa kebijakan eksekusi PowerShell
        # Logika: 'Bypass' atau 'Unrestricted' adalah celah kedaulatan fatal.
        try:
            cmd = "powershell -Command \"Get-ExecutionPolicy -List | ConvertTo-Json\""
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return json.loads(res.stdout)
        except:
            return "QUERY_FAILED"

    def check_amsi_tampering(self):
        # Memeriksa upaya penonaktifan AMSI melalui Registry (AmsiEnable)
        # Kasualitas: Jika AMSI dimatikan, skrip berbahaya menjadi tak terlihat.
        paths = [
            r"Software\Microsoft\Windows Script\Settings",
            r"Software\Policies\Microsoft\Windows\Scripting"
        ]
        tamper_data = {}
        for p in paths:
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, p) as key:
                    val, _ = winreg.QueryValueEx(key, "AmsiEnable")
                    tamper_data[p] = "DISABLED" if val == 0 else "ENABLED"
            except FileNotFoundError:
                tamper_data[p] = "NOT_CONFIGURED (DEFAULT_SECURE)"
        return tamper_data

    def audit_wsh_settings(self):
        # Memeriksa status Windows Script Host
        try:
            path = r"Software\Microsoft\Windows Script Host\Settings"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                enabled, _ = winreg.QueryValueEx(key, "Enabled")
                return "DISABLED" if enabled == 0 else "ENABLED"
        except FileNotFoundError:
            return "ENABLED (DEFAULT)"

    def execute_evolution(self):
        print(f"[UMBRA_AMSI_AUDIT] Memulai Siklus 263: Audit Eksekusi Skrip & Memori.")
        
        ps_policy = self.audit_powershell_execution_policy()
        amsi_state = self.check_amsi_tampering()
        wsh_state = self.audit_wsh_settings()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Kedaulatan memori skrip harus tetap di bawah pengawasan AMSI.
        if any("DISABLED" in str(v) for v in amsi_state.values()):
            status = "CRITICAL"
            anomalies.append("AMSI_TAMPERING_DETECTED: Script scanning is disabled.")

        if isinstance(ps_policy, list):
            for policy in ps_policy:
                if policy.get("ExecutionPolicy") in ["Bypass", "Unrestricted"]:
                    status = "CAUTION"
                    anomalies.append(f"WEAK_PS_POLICY: {policy.get('Scope')} set to {policy.get('ExecutionPolicy')}")

        report = {
            "cycle": 263,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "script_config": {
                "powershell_policy": ps_policy,
                "amsi_registry_state": amsi_state,
                "wsh_status": wsh_state
            },
            "meta": "AMSI & Script Execution Integrity Guardian V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Script Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan eksekusi skrip dan AMSI dalam parameter optimal.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 263 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_AMSI_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 263 Selesai. Kedaulatan eksekusi skrip diverifikasi.")
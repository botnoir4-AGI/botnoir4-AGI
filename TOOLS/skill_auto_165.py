# auto_165
import winreg
import json
import os
from datetime import datetime

class AppInitAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "appinit_audit.json")
        self.reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_appinit(self):
        print(f"[APPINIT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as key:
                # 1. Cek apakah AppInit_DLLs diaktifkan
                try:
                    load_val, _ = winreg.QueryValueEx(key, "LoadAppInit_DLLs")
                    if load_val == 1:
                        findings.append({"metric": "LOAD_STATUS", "value": "ENABLED", "risk": "MEDIUM_SURFACE_INCREASE"})
                except FileNotFoundError:
                    pass

                # 2. Audit daftar DLL
                try:
                    dlls, _ = winreg.QueryValueEx(key, "AppInit_DLLs")
                    if dlls.strip():
                        findings.append({
                            "metric": "DLL_LIST",
                            "content": dlls,
                            "risk": "HIGH_GLOBAL_INJECTION_RISK"
                        })
                except FileNotFoundError:
                    pass
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_appinit()
        status = "CRITICAL" if any(a.get("risk") == "HIGH_GLOBAL_INJECTION_RISK" for a in anomalies) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "AppInit_DLLs Injection Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] User-Mode Injection Surface: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a['metric']} -> {a.get('content') or a.get('value')}")
        else:
            print("[SAFE] Tidak ditemukan entri AppInit_DLLs yang aktif.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.log_file}")

if __name__ == "__main__":
    auditor = AppInitAuditor()
    auditor.execute_audit()
# auto_166
import winreg
import json
import os
import subprocess
from datetime import datetime

class ServiceDLLSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "service_dll_audit.json")
        self.reg_base = r"SYSTEM\CurrentControlSet\Services"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_service_dlls(self):
        print(f"[SERVICE_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_base) as services_key:
                idx = 0
                while True:
                    try:
                        service_name = winreg.EnumKey(services_key, idx)
                        param_path = f"{self.reg_base}\\{service_name}\\Parameters"
                        try:
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, param_path) as param_key:
                                dll_path, _ = winreg.QueryValueEx(param_key, "ServiceDll")
                                # Heuristik: DLL di luar System32 atau folder Program Files resmi
                                dll_lower = str(dll_path).lower()
                                if not ("system32" in dll_lower or "syswow64" in dll_lower or "progra~" in dll_lower):
                                    findings.append({
                                        "service": service_name,
                                        "dll": dll_path,
                                        "risk": "SUSPICIOUS_SERVICE_DLL_LOCATION"
                                    })
                        except FileNotFoundError:
                            pass
                        idx += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_service_dlls()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Windows Service DLL Hijacking & Path Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] System Service Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Service '{a['service']}' memuat DLL non-standar: {a['dll']}")
        else:
            print("[SAFE] Tidak ditemukan ServiceDll dengan path mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = ServiceDLLSentinel()
    sentinel.execute_audit()
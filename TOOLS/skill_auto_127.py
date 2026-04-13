# auto_127
import winreg
import json
import os
from datetime import datetime

class ServiceDLLSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "service_dll_audit.json")
        self.services_path = r"SYSTEM\CurrentControlSet\Services"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_service_parameters(self):
        print(f"[SERVICE_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.services_path) as services_key:
                i = 0
                while True:
                    try:
                        service_name = winreg.EnumKey(services_key, i)
                        param_path = rf"{self.services_path}\{service_name}\Parameters"
                        try:
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, param_path) as param_key:
                                dll_path, _ = winreg.QueryValueEx(param_key, "ServiceDll")
                                # Heuristik: Tandai jika DLL tidak berada di %SystemRoot%
                                dll_lower = dll_path.lower()
                                if not any(x in dll_lower for x in ["c:\\windows\\system32", "systemroot", "%systemroot%"]):
                                    findings.append({
                                        "service": service_name,
                                        "dll": dll_path,
                                        "risk": "SUSPICIOUS_SERVICE_DLL_LOCATION"
                                    })
                        except FileNotFoundError:
                            pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Access Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.audit_service_parameters()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "target": "svchost Shared Service DLL Integrity"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Service Infrastructure Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Service DLL Hijack Terdeteksi! Service: {a['service']} -> Path: {a['dll']}")
        else:
            print("[SAFE] Tidak ditemukan ServiceDLL dengan jalur eksekusi mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = ServiceDLLSentinel()
    sentinel.execute_audit()
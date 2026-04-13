# auto_253
import subprocess
import json
import os
import psutil
from datetime import datetime

class UMBRA_Service_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "service_integrity_v253.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_security_services(self):
        # Memeriksa status layanan keamanan kritis (Defender, WinDefend, dll)
        critical_services = ["WinDefend", "MpsSvc", "Sense", "WdNisSvc"]
        service_status = {}
        for svc in critical_services:
            try:
                cmd = f"sc query {svc}"
                res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                if "RUNNING" in res.stdout:
                    service_status[svc] = "ACTIVE"
                elif "STOPPED" in res.stdout:
                    service_status[svc] = "DISABLED_OR_STOPPED"
                else:
                    service_status[svc] = "NOT_FOUND"
            except:
                service_status[svc] = "QUERY_FAILED"
        return service_status

    def detect_unsigned_services(self):
        # Mendeteksi layanan yang tidak memiliki deskripsi atau path mencurigakan (Temp/Downloads)
        suspicious_services = []
        try:
            cmd = "wmic service get name, pathname, startname /format:csv"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = res.stdout.splitlines()
            for line in lines:
                if line.strip() and "Node," not in line:
                    if any(path in line.lower() for path in [r"\temp\\", r"\users\\", r"appdata"]):
                        suspicious_services.append(line.strip())
        except:
            pass
        return suspicious_services

    def execute_evolution(self):
        print(f"[UMBRA_SERVICE_AUDIT] Memulai Siklus 253: Audit Integritas Layanan Sistem.")
        
        sec_status = self.audit_security_services()
        suspicious_svc = self.detect_unsigned_services()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Jika layanan pertahanan mati, sistem dalam status VULNERABLE.
        if any(v == "DISABLED_OR_STOPPED" for v in sec_status.values()):
            status = "VULNERABLE"
            for k, v in sec_status.items():
                if v == "DISABLED_OR_STOPPED":
                    anomalies.append(f"SECURITY_SERVICE_DOWN: {k}")

        if suspicious_svc:
            status = "CRITICAL"
            for s in suspicious_svc:
                anomalies.append(f"SUSPICIOUS_SERVICE_PATH: {s}")

        report = {
            "cycle": 253,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "security_services": sec_status,
            "suspicious_services_found": len(suspicious_svc),
            "meta": "Service Persistence & Integrity Guardian V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Service Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Layanan sistem kritis berjalan dalam parameter kedaulatan.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 253 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Service_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 253 Selesai. Integritas layanan dikunci.")
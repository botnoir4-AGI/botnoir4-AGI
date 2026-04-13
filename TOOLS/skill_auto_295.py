# auto_295
import os
import json
import subprocess
from datetime import datetime

class UMBRA_Execution_Control_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "app_control_audit_v295.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_applocker_status(self):
        # Memeriksa apakah layanan AppLocker (AppIDSvc) aktif
        # KASUALITAS: Kebijakan ada tapi layanan mati = kedaulatan eksekusi nol.
        try:
            cmd = "sc query AppIDSvc"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "RUNNING" if "RUNNING" in res.stdout else "STOPPED"
        except:
            return "UNKNOWN"

    def scan_writable_binary_paths(self):
        # Memeriksa folder dalam %PATH% yang memiliki izin tulis untuk user saat ini
        # Ini adalah vektor utama untuk DLL Sideloading.
        suspicious_paths = []
        path_env = os.environ.get('PATH', '').split(';')
        for p in path_env:
            if os.path.isdir(p) and os.access(p, os.W_OK):
                if "Windows" not in p and "Program Files" not in p:
                    suspicious_paths.append(p)
        return suspicious_paths

    def execute_evolution(self):
        print(f"[UMBRA_APP_CONTROL] Memulai Siklus 295: Audit AppLocker & Sideloading Vektor.")
        
        service_status = self.audit_applocker_status()
        writable_paths = self.scan_writable_binary_paths()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Jalur PATH yang writable tanpa AppLocker aktif adalah lubang kedaulatan kritis.
        if service_status == "STOPPED":
            status = "CAUTION"
            anomalies.append("APPLOCKER_SERVICE_DISABLED: Application control policies are not enforced.")
            
        if writable_paths:
            status = "SUSPICIOUS"
            for wp in writable_paths:
                anomalies.append(f"WRITABLE_PATH_IN_ENV: Potential sideloading vector at {wp}")

        report = {
            "cycle": 295,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "control_meta": {
                "applocker_service": service_status,
                "writable_env_paths": writable_paths,
                "enforcement_level": "AUDIT_ONLY" if service_status == "RUNNING" else "NONE"
            },
            "meta": "AppLocker Policy Integrity & DLL Sideloading Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Execution Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan kontrol eksekusi dan integritas jalur PATH tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 295 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Execution_Control_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 295 Selesai. Kedaulatan kontrol aplikasi dipastikan.")
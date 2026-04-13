# auto_275
import os
import json
import subprocess
import ctypes
from datetime import datetime

class UMBRA_Execution_Guardian:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "execution_integrity_v275.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_applocker_status(self):
        # Memeriksa apakah layanan AppLocker (AppIDSvc) aktif
        try:
            cmd = "sc query AppIDSvc"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "RUNNING" if "RUNNING" in res.stdout else "STOPPED"
        except:
            return "UNKNOWN"

    def scan_dll_sideloading_vectors(self):
        # Memindai folder writable yang sering dieksploitasi untuk sideloading
        vectors = []
        target_paths = [os.environ.get('TEMP'), r"C:\Users\Public", os.environ.get('APPDATA')]
        for path in target_paths:
            if not path: continue
            try:
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if file.lower().endswith(".dll"):
                            vectors.append(os.path.join(root, file))
                    if len(vectors) > 20: break # Optimasi siklus
            except:
                continue
        return vectors

    def check_code_integrity_policy(self):
        # Memeriksa status Device Guard / Code Integrity Policy
        try:
            path = r"C:\Windows\System32\CodeIntegrity\SIPolicy.p7b"
            return "EXISTS" if os.path.exists(path) else "NOT_FOUND"
        except:
            return "ERROR"

    def execute_evolution(self):
        print(f"[UMBRA_EXEC_GUARD] Memulai Siklus 275: Audit Integritas Eksekusi.")
        
        applocker = self.audit_applocker_status()
        dll_vectors = self.scan_dll_sideloading_vectors()
        ci_policy = self.check_code_integrity_policy()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Tanpa AppLocker atau CI Policy, kedaulatan eksekusi bersifat permisif.
        if applocker == "STOPPED":
            status = "CAUTION"
            anomalies.append("APPLOCKER_DISABLED: Application control is not enforced.")
        
        if len(dll_vectors) > 5:
            status = "SUSPICIOUS"
            anomalies.append(f"DLL_SIDELOADING_RISK: {len(dll_vectors)} DLLs found in writable user directories.")

        report = {
            "cycle": 275,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "execution_meta": {
                "applocker_service": applocker,
                "code_integrity_found": ci_policy,
                "potential_dll_vectors": len(dll_vectors)
            },
            "meta": "AppLocker Policy & DLL Sideloading Guardian V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Execution Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan kontrol aplikasi dan integritas biner dalam parameter optimal.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 275 terarsip: {self.report_file}")

if __name__ == "__main__":
    guardian = UMBRA_Execution_Guardian()
    guardian.execute_evolution()
    print("[FINALITAS] Siklus 275 Selesai. Kedaulatan eksekusi biner divalidasi.")
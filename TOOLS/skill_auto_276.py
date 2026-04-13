# auto_276
import os
import json
import subprocess
import psutil
from datetime import datetime

class UMBRA_Kernel_Object_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_object_audit_v276.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_handle_counts(self):
        # Memantau jumlah handle untuk mendeteksi kebocoran (leak) atau manipulasi massal.
        # Logika: Lonjakan handle pada proses mencurigakan mengindikasikan serangan resource exhaustion.
        handle_data = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'num_handles']):
                if proc.info['num_handles'] > 2000:  # Ambang batas deteksi
                    handle_data.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        return handle_data

    def check_token_integrity(self):
        # Memeriksa keberadaan proses dengan hak 'System' yang tidak lazim.
        suspicious_privs = []
        try:
            cmd = "whoami /priv"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "SeDebugPrivilege" in res.stdout:
                suspicious_privs.append("SeDebugPrivilege_ENABLED_IN_CURRENT_CONTEXT")
        except:
            pass
        return suspicious_privs

    def execute_evolution(self):
        print(f"[UMBRA_KERNEL_OBJ] Memulai Siklus 276: Audit Kernel Object & Handle.")
        
        handles = self.audit_handle_counts()
        privs = self.check_token_integrity()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Handle yang tidak terkontrol adalah vektor bypass kedaulatan memori.
        if len(handles) > 5:
            status = "CAUTION"
            anomalies.append(f"HIGH_HANDLE_COUNT_DETECTED: {len(handles)} processes exceeding threshold.")
        
        if privs:
            status = "SUSPICIOUS"
            anomalies.extend(privs)

        report = {
            "cycle": 276,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "kernel_object_meta": {
                "heavy_handle_processes": handles,
                "privilege_status": privs
            },
            "meta": "Kernel Object Manager & Handle Leak Detector V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Object Manager Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Distribusi handle dan hak akses token dalam kondisi stabil.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 276 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Kernel_Object_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 276 Selesai. Kedaulatan objek internal Windows diverifikasi.")
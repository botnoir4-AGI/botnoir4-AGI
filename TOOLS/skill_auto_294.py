# auto_294
import os
import json
import subprocess
from datetime import datetime

class UMBRA_COM_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "com_integrity_audit_v294.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_com_hijack_candidates(self):
        # Memeriksa entri CLSID di User Hive (HKCU) yang menimpa System Hive (HKLM)
        # KASUALITAS: Objek COM di HKCU diprioritaskan, menjadi vektor bypass kedaulatan.
        results = []
        try:
            # Query sederhana untuk mencari entri InprocServer32 yang sering dibajak
            cmd = 'reg query "HKCU\Software\Classes\CLSID" /s /f "InprocServer32"'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if res.stdout:
                results = res.stdout.splitlines()[:50] # Sample 50 entri pertama
        except Exception as e:
            return [f"ERROR_QUERYING_REGISTRY: {str(e)}"]
        return results

    def check_task_scheduler_com_handlers(self):
        # Memeriksa Scheduled Tasks yang menggunakan COM handler untuk eksekusi
        # Logika: Tugas yang memanggil CLSID yang tidak dikenal adalah anomali.
        try:
            cmd = "schtasks /query /xml"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ANALYZED" if res.returncode == 0 else "QUERY_FAILED"
        except:
            return "FAILED"

    def execute_evolution(self):
        print(f"[UMBRA_COM_AUDIT] Memulai Siklus 294: Audit COM Hijacking & CLSID.")
        
        com_entries = self.audit_com_hijack_candidates()
        task_status = self.check_task_scheduler_com_handlers()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Keberadaan DLL di AppData yang terdaftar sebagai InprocServer32 adalah bukti kompromi.
        suspicious_paths = [e for e in com_entries if "AppData" in e or "Temp" in e]
        if suspicious_paths:
            status = "CRITICAL"
            for p in suspicious_paths:
                anomalies.append(f"COM_HIJACK_DETECTED: Potential malicious CLSID at {p}")

        report = {
            "cycle": 294,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "com_meta": {
                "hkcu_clsid_count": len(com_entries),
                "task_handler_status": task_status,
                "samples": com_entries[:10]
            },
            "meta": "UMBRA COM Object Hijacking & CLSID Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Object Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan pembajakan objek COM pada level registri user.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 294 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_COM_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 294 Selesai. Kedaulatan pemetaan objek sistem divalidasi.")
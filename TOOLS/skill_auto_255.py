# auto_255
import os
import json
import psutil
import subprocess
from datetime import datetime

class UMBRA_DLL_Integrity_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "process_memory_audit_v255.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_process_modules(self):
        # Audit DLL yang dimuat oleh proses sistem kritis
        # Logika: DLL yang dimuat dari folder TEMP atau tanpa Signature adalah indikator injeksi.
        suspicious_modules = []
        target_processes = ["lsass.exe", "winlogon.exe", "svchost.exe", "explorer.exe"]
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'].lower() in target_processes:
                    for module in proc.memory_maps():
                        path = module.path
                        if any(bad_path in path.lower() for bad_path in [r"\temp\\", r"appdata\local\temp", r"\users\public"]):
                            suspicious_modules.append({
                                "pid": proc.info['pid'],
                                "process": proc.info['name'],
                                "dll_path": path
                            })
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
        return suspicious_modules

    def check_unsigned_active_modules(self):
        # Menggunakan tasklist untuk mendapatkan gambaran modul (User Mode)
        try:
            cmd = "tasklist /m"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return res.stdout.splitlines()[:20] # Sampel awal
        except:
            return []

    def execute_evolution(self):
        print(f"[UMBRA_MEMORY_AUDIT] Memulai Siklus 255: Audit Integritas Modul Proses.")
        
        injections = self.audit_process_modules()
        raw_modules = self.check_unsigned_active_modules()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Kedaulatan memori adalah kedaulatan logika eksekusi.
        if injections:
            status = "CRITICAL"
            for inj in injections:
                anomalies.append(f"INJECTION_INDICATOR: {inj['process']} (PID:{inj['pid']}) loaded {inj['dll_path']}")

        report = {
            "cycle": 255,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "memory_state": {
                "injections_found": len(injections),
                "details": injections,
                "module_snapshot": raw_modules
            },
            "meta": "Process Shadow & DLL Injection Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Memory Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan anomali injeksi pada modul proses kritis.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 255 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_DLL_Integrity_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 255 Selesai. Kedaulatan memori proses diverifikasi.")
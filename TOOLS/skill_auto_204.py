# auto_204
import psutil
import json
import os
import ctypes
from datetime import datetime

class UMBRA_InjectionSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "injection_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_remote_threads(self):
        print(f"[INJECTION_AUDIT_INIT] {datetime.now().isoformat()}")
        suspicious_processes = []
        
        # Iterasi proses untuk mendeteksi anomali memori/modul
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                # Logika Kasualitas: Cek proses yang memuat modul dari lokasi tidak lazim
                # atau memiliki deskripsi modul yang mencurigakan
                for module in proc.memory_maps():
                    path = module.path.lower()
                    if any(x in path for x in ["temp", "appdata\\local\\temp", "users\\public"]):
                        suspicious_processes.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "suspicious_module": path,
                            "reason": "MODULE_LOADED_FROM_TEMP"
                        })
                        break
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
        return suspicious_processes

    def check_global_hooks(self):
        # Deteksi sederhana untuk hook via registry (AppInit_DLLs)
        hooks = []
        try:
            import winreg
            path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                val, _ = winreg.QueryValueEx(key, "AppInit_DLLs")
                if val:
                    hooks.append({"type": "AppInit_DLLs", "value": val})
        except:
            pass
        return hooks

    def execute_audit(self):
        injections = self.scan_remote_threads()
        registry_hooks = self.check_global_hooks()
        
        # Logika Finalitas: Kedaulatan memori proses harus murni tanpa injeksi eksternal
        status = "STABLE"
        anomalies = []

        if injections:
            status = "CRITICAL"
            for inj in injections:
                anomalies.append(f"INJECTION_DETECTED: {inj['name']} (PID: {inj['pid']}) memuat {inj['suspicious_module']}")

        if registry_hooks:
            status = "CAUTION"
            for hook in registry_hooks:
                anomalies.append(f"GLOBAL_HOOK: {hook['type']} terdeteksi aktif: {hook['value']}")

        report = {
            "cycle": 204,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "meta": "Process Memory Integrity & DLL Injection Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Memory Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan tanda-tanda injeksi DLL atau global hooking.")

        print(f"[AUDIT_COMPLETE] Report saved at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_InjectionSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 204 Selesai. Integritas memori proses diverifikasi.")
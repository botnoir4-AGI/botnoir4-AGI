# auto_119
import os
import json
import psutil
from datetime import datetime

class GDIAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "gdi_integrity_audit.json")
        self.system_path = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'System32').lower()
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_gdi_modules(self):
        print(f"[GDI_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                if proc.info['exe']:
                    p = psutil.Process(proc.info['pid'])
                    for module in p.memory_maps():
                        mod_path = module.path.lower()
                        # Deteksi DLL grafis standar yang dimuat dari luar System32/WinSxS
                        if "gdiplus.dll" in mod_path or "gdi32.dll" in mod_path:
                            if self.system_path not in mod_path and "winsxs" not in mod_path:
                                anomalies.append({
                                    "pid": proc.info['pid'],
                                    "process": proc.info['name'],
                                    "suspicious_dll": module.path,
                                    "risk": "DLL_SIDE_LOADING_DETECTION"
                                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return anomalies

    def execute_audit(self):
        threats = self.scan_gdi_modules()
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "audit_target": "Graphics Device Interface (GDI) Subsystem"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] GDI Subsystem Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Hijack Terdeteksi pada {t['process']} (PID: {t['pid']}) -> {t['suspicious_dll']}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada pemuatan modul GDI/grafis.")

        print(f"[AUDIT_COMPLETE] Log disimpan di: {self.log_file}")

if __name__ == "__main__":
    sentinel = GDIAuditor()
    sentinel.execute_audit()
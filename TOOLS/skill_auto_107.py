# auto_107
import psutil
import os
import json
from datetime import datetime

class DLLHijackAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "dll_hijack_audit.json")
        self.trusted_paths = [
            os.environ.get('SystemRoot', 'C:\\Windows').lower(),
            os.environ.get('ProgramFiles', 'C:\\Program Files').lower(),
            os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)').lower()
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_process_modules(self):
        print(f"[DLL_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                # Fokus pada proses sistem atau aplikasi yang berjalan
                if proc.info['exe']:
                    p = psutil.Process(proc.info['pid'])
                    modules = p.memory_maps()
                    
                    for mod in modules:
                        path = mod.path.lower()
                        # Heuristik: DLL dimuat dari folder User, Temp, atau lokasi non-standar
                        if path.endswith('.dll'):
                            is_trusted = any(path.startswith(tp) for tp in self.trusted_paths)
                            if not is_trusted:
                                anomalies.append({
                                    "pid": proc.info['pid'],
                                    "process": proc.info['name'],
                                    "dll_path": mod.path,
                                    "risk": "NON_STANDARD_DLL_LOCATION"
                                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return anomalies

    def execute_audit(self):
        threats = self.scan_process_modules()
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "summary": f"Detected {len(threats)} DLLs running from suspicious locations."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] DLL Search Order Integrity: {status}")
        if threats:
            # Print unik berdasarkan nama proses untuk efisiensi output
            unique_procs = set([t['process'] for t in threats])
            print(f"[!] ALERT: {len(threats)} DLL mencurigakan ditemukan pada proses: {', '.join(list(unique_procs)[:5])}")
        else:
            print("[SAFE] Semua DLL dimuat dari lokasi terpercaya.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = DLLHijackAuditor()
    sentinel.execute_audit()
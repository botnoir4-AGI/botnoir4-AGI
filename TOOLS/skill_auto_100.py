# auto_100
import ctypes
import os
import json
import psutil
from datetime import datetime

class MemoryIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "memory_ghost_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_rwx_unbacked(self):
        print(f"[MEMORY_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                # Filter proses sistem krusial
                if proc.info['name'].lower() in ['svchost.exe', 'explorer.exe', 'lsass.exe']:
                    p = psutil.Process(proc.info['pid'])
                    memory_maps = p.memory_maps(grouped=False)
                    
                    for m in memory_maps:
                        # Heuristik: Cari region memori yang bisa dieksekusi tapi tidak memiliki file (unbacked)
                        # Ini sering menunjukkan Reflective DLL atau shellcode injection
                        if 'x' in m.perms.lower() and not m.path.startswith('C:\\'):
                            anomalies.append({
                                "pid": proc.info['pid'],
                                "name": proc.info['name'],
                                "address": m.addr,
                                "perms": m.perms,
                                "risk": "UNBACKED_EXECUTABLE_MEMORY"
                            })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return anomalies

    def execute_audit(self):
        memory_threats = self.scan_rwx_unbacked()
        status = "CRITICAL" if memory_threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_injections": memory_threats,
            "meta": "Reflective DLL & Process Ghosting Heuristic Scan"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Volatile Memory Integrity: {status}")
        if memory_threats:
            for t in memory_threats[:5]: # Print top 5
                print(f"[!] ALERT: Injeksi Memori Terdeteksi di {t['name']} (PID: {t['pid']}) @ {t['address']}")
        else:
            print("[SAFE] Tidak ditemukan executable memory region yang mencurigakan (unbacked).")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = MemoryIntegritySentinel()
    sentinel.execute_audit()
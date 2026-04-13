# auto_36
import subprocess
import json
import os
import csv
from datetime import datetime

class MemoryStaggerScanner:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "memory_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_process_data(self):
        print(f"[MEM_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil daftar proses dengan konsumsi memori tinggi dan path executable
            cmd = 'wmic process get Name, ProcessId, WorkingSetSize, ExecutablePath /format:csv'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_memory(self, raw_csv):
        anomalies = []
        lines = raw_csv.strip().split('\n')
        
        # Ambang batas 200MB untuk proses mencurigakan non-sistem (dalam bytes)
        MEMORY_THRESHOLD = 200 * 1024 * 1024 
        
        for line in lines:
            if line and not line.startswith("Node") and "ExecutablePath" not in line:
                parts = line.split(',')
                if len(parts) >= 5:
                    exe_path = parts[1].lower().strip()
                    name = parts[2]
                    pid = parts[3]
                    mem_usage = parts[4].strip()
                    
                    try:
                        mem_bytes = int(mem_usage)
                        # Heuristik: Memori tinggi + Lokasi User/Temp
                        is_suspicious_path = any(p in exe_path for p in ["\\users\\", "\\temp\\", "\\appdata\\"])
                        
                        if is_suspicious_path or (mem_bytes > MEMORY_THRESHOLD and "windows\\system32" not in exe_path):
                            anomalies.append({
                                "pid": pid,
                                "name": name,
                                "usage_mb": round(mem_bytes / (1024 * 1024), 2),
                                "path": exe_path,
                                "risk": "HIGH_MEM_OR_UNTRUSTED_PATH"
                            })
                    except ValueError:
                        continue
        return anomalies

    def execute_audit(self):
        raw_data = self.get_process_data()
        if "ERROR" in raw_data:
            print(f"[!] Kegagalan Koleksi Data: {raw_data}")
            return

        threats = self.analyze_memory(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "detected_anomalies": threats,
            "system_ram_state": "MONITORED"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Memory Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: {t['name']} (PID: {t['pid']}) menggunakan {t['usage_mb']} MB di {t['path']}")
        else:
            print("[SAFE] Tidak ada anomali footprint memori yang terdeteksi.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    scanner = MemoryStaggerScanner()
    scanner.execute_audit()
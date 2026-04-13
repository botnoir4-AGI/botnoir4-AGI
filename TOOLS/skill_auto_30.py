# auto_30
import os
import psutil
import json
import time
import statistics
from datetime import datetime

class EntropyWatchdog:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.entropy_log = os.path.join(self.output_dir, "memory_entropy.json")
        self.pid = os.getpid()
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def analyze_memory_jitter(self):
        """Menganalisa variansi penggunaan memori untuk mendeteksi jittering yang mencurigakan."""
        samples = []
        process = psutil.Process(self.pid)
        for _ in range(10):
            samples.append(process.memory_info().rss)
            time.sleep(0.1)
        
        # Hitung koefisien variasi
        std_dev = statistics.stdev(samples)
        mean_val = statistics.mean(samples)
        cv = (std_dev / mean_val) * 100 if mean_val > 0 else 0
        return cv, samples

    def execute_audit(self):
        print(f"[ENTROPY_WATCHDOG_INIT] Cycle 30 | PID: {self.pid}")
        
        jitter_score, raw_samples = self.analyze_memory_jitter()
        
        # Logika Kasualitas: CV > 2% pada idle menunjukkan alokasi memori yang tidak stabil/mencurigakan
        status = "STABLE"
        if jitter_score > 2.0:
            status = "HIGH_JITTER_DETECTED"

        audit_data = {
            "timestamp": datetime.now().isoformat(),
            "pid": self.pid,
            "jitter_score": round(jitter_score, 4),
            "memory_mean_bytes": statistics.mean(raw_samples),
            "status": status
        }

        # Persistent Update
        history = []
        if os.path.exists(self.entropy_log):
            try:
                with open(self.entropy_log, 'r') as f:
                    history = json.load(f)
            except: pass
            
        history.append(audit_data)
        with open(self.entropy_log, 'w') as f:
            json.dump(history[-50:], f, indent=4)

        print(f"[MEM_JITTER] Score: {jitter_score}%")
        print(f"[MEM_STATE] Status: {status}")
        
        if status != "STABLE":
            print("[!] WARNING: Memory instability detected. Potential heap spray or leak.")
        else:
            print("[STATUS] Memory entropy within normal parameters.")

        print(f"[AUDIT_COMPLETE] Telemetry secured at {self.entropy_log}")

if __name__ == "__main__":
    watchdog = EntropyWatchdog()
    watchdog.execute_audit()
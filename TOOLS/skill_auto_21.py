# auto_21
import os
import math
import json
from datetime import datetime

class EntropyWatchdog:
    def __init__(self, target_dir=r"C:\UMBRA_CORE"):
        self.target_dir = target_dir
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "entropy_audit.json")
        self.entropy_threshold = 7.5  # Skor mendekati 8 menunjukkan enkripsi/kompresi tinggi
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def calculate_entropy(self, filepath):
        """Menghitung Shannon Entropy dari sebuah file."""
        try:
            with open(filepath, 'rb') as f:
                data = f.read()
            if not data:
                return 0
            entropy = 0
            for x in range(256):
                p_x = data.count(x) / len(data)
                if p_x > 0:
                    entropy += - p_x * math.log(p_x, 2)
            return entropy
        except Exception:
            return 0

    def run_audit(self):
        print(f"[ENTROPY_WATCHDOG_INIT] {datetime.now().isoformat()}")
        suspect_files = []
        total_scanned = 0

        for root, _, files in os.walk(self.target_dir):
            for name in files:
                if name.endswith(('.py', '.json', '.txt', '.db')):
                    path = os.path.join(root, name)
                    entropy_score = self.calculate_entropy(path)
                    total_scanned += 1
                    
                    if entropy_score > self.entropy_threshold:
                        suspect_files.append({
                            "path": path,
                            "entropy": round(entropy_score, 4)
                        })

        audit_data = {
            "timestamp": datetime.now().isoformat(),
            "scanned": total_scanned,
            "anomalies_found": len(suspect_files),
            "suspects": suspect_files,
            "status": "SECURE" if not suspect_files else "DANGER"
        }

        with open(self.log_file, 'w') as f:
            json.dump(audit_data, f, indent=4)

        print(f"[TOTAL_SCANNED] {total_scanned} files.")
        if suspect_files:
            print(f"[!] WARNING: {len(suspect_files)} high-entropy files detected!")
            for s in suspect_files:
                print(f"  -> {s['path']} (Entropy: {s['entropy']})")
        else:
            print("[STATUS] No signs of unauthorized file encryption.")

        print(f"[AUDIT_COMPLETE] Entropy report: {self.log_file}")

if __name__ == "__main__":
    watchdog = EntropyWatchdog()
    watchdog.run_audit()
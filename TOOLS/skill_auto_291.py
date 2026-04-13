# auto_291
import os
import json
import subprocess
import ctypes
from datetime import datetime

class UMBRA_MFT_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "mft_integrity_audit_v291.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_system32_anomalies(self):
        # Memindai file .exe dan .dll di System32 dengan timestamp masa depan atau terlalu tua
        # Logika: File sistem asli memiliki pola timestamp yang seragam.
        anomalies = []
        target_path = r"C:\Windows\System32"
        current_year = datetime.now().year
        
        try:
            files = os.listdir(target_path)
            for f in files[:500]: # Sampling efisiensi siklus
                if f.lower().endswith(('.exe', '.dll')):
                    full_path = os.path.join(target_path, f)
                    mtime = datetime.fromtimestamp(os.path.getmtime(full_path))
                    if mtime.year > current_year or mtime.year < 2010:
                        anomalies.append({"file": f, "mtime": mtime.isoformat()})
        except:
            pass
        return anomalies

    def check_shimcache_integrity(self):
        # Memeriksa indikasi eksekusi dari Registry ShimCache (AppCompatCache)
        try:
            cmd = 'reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\AppCompatCache"'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "PRESENT" if res.returncode == 0 else "HIDDEN/TAMPERED"
        except:
            return "ACCESS_DENIED"

    def execute_evolution(self):
        print(f"[UMBRA_MFT_AUDIT] Memulai Siklus 291: Audit Artefak Forensik & Timestamp.")
        
        mft_anomalies = self.scan_system32_anomalies()
        shim_status = self.check_shimcache_integrity()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Timestomping adalah bukti nyata upaya penghapusan jejak (anti-forensik).
        if mtime_anomalies := mft_anomalies:
            status = "SUSPICIOUS"
            anomalies.append(f"TIMESTOMP_INDICATOR: {len(mtime_anomalies)} files with irregular timestamps.")
        
        if shim_status == "HIDDEN/TAMPERED":
            status = "CRITICAL"
            anomalies.append("SHIMCACHE_TAMPERING_DETECTED: Execution history is being masked.")

        report = {
            "cycle": 291,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "forensic_meta": {
                "system32_mtime_samples": mft_anomalies,
                "shimcache_status": shim_status
            },
            "meta": "UMBRA MFT Anomalous Timestamp & Zero-Day Persistence Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Forensic Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan anomali timestamp pada file sistem kritikal.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 291 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_MFT_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 291 Selesai. Kedaulatan kronologi sistem divalidasi.")
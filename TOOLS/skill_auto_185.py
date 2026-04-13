# auto_185
import subprocess
import json
import os
from datetime import datetime

class UMBRA_ServiceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "service_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_services(self):
        print(f"[SERVICE_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan wmic untuk mendapatkan detail service yang bukan milik sistem standar
        # Fokus pada service yang dijalankan secara otomatis tetapi tidak berada di System32
        cmd = 'wmic service where "startmode=\'Auto\' and not pathname like \'%system32%\'" get name,pathname,startname /format:csv'
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            lines = result.stdout.strip().split('\n')
            
            if len(lines) > 1:
                # Lewati header
                for line in lines[1:]:
                    if not line.strip(): continue
                    parts = line.split(',')
                    if len(parts) >= 4:
                        findings.append({
                            "service_name": parts[1],
                            "path": parts[2],
                            "account": parts[3],
                            "risk": "NON_SYSTEM_AUTO_SERVICE"
                        })
        except Exception as e:
            print(f"[!] Service Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.audit_services()
        status = "STABLE"
        
        # Filter positif palsu yang umum (misal: Chrome, NVIDIA, etc)
        suspicious = []
        trusted_keywords = ["google", "nvidia", "steam", "amd", "intel", "driver"]
        
        for a in anomalies:
            if not any(kw in a['path'].lower() for kw in trusted_keywords):
                suspicious.append(a)
        
        if suspicious:
            status = "CRITICAL"
        
        report = {
            "cycle": 185,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_anomalies": suspicious,
            "meta": "Windows Service Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Service Integrity: {status}")
        if suspicious:
            for s in suspicious:
                print(f"[!] ALERT: Service Pihak Ketiga Terdeteksi! Nama: {s['service_name']} | Path: {s['path']}")
        else:
            print("[SAFE] Tidak ditemukan service otomatis yang mencurigakan di luar direktori sistem.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_ServiceSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Eksekusi Siklus 185 Selesai. Kedaulatan terjaga.")
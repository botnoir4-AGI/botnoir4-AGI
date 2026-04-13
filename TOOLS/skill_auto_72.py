# auto_72
import subprocess
import json
import os
from datetime import datetime

class ProcessGhostSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "process_ghost_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_process_anomalies(self):
        print(f"[PROCESS_AUDIT_INIT] {datetime.now().isoformat()}")
        # Mendeteksi proses yang berjalan dari lokasi non-standar atau tanpa deskripsi perusahaan
        try:
            ps_script = (
                "Get-Process | Where-Object {$_.Path -notlike '*Windows\\System32*' -and $_.Path -notlike '*Program Files*'} | "
                "Select-Object Id, ProcessName, Path, @{Name='Company';Expression={$_.MainModule.FileVersionInfo.CompanyName}} | "
                "ConvertTo-Json"
            )
            cmd = f'powershell -Command "{ps_script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=45, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_memory_integrity(self, raw_json):
        anomalies = []
        if not raw_json or "ERROR" in raw_json.upper():
            return anomalies

        try:
            data = json.loads(raw_json)
            if isinstance(data, dict): data = [data]
            
            for proc in data:
                path = str(proc.get("Path", "")).lower()
                company = str(proc.get("Company", "")).lower()
                
                # Heuristik: Proses tanpa identitas perusahaan atau di folder Temp/AppData
                if not company or "temp" in path or "appdata" in path:
                    anomalies.append({
                        "pid": proc.get("Id"),
                        "name": proc.get("ProcessName"),
                        "path": path,
                        "risk": "SUSPICIOUS_MEMORY_ORIGIN"
                    })
        except Exception as e:
            print(f"[!] Parsing Error: {str(e)}")
            
        return anomalies

    def execute_audit(self):
        raw_output = self.get_process_anomalies()
        threats = self.analyze_memory_integrity(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_anomalies": threats,
            "total_scanned": len(raw_output) if raw_output else 0
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Process Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Potensi Process Hollowing/Ghosting: {t['name']} (PID: {t['pid']})")
        else:
            print("[SAFE] Tidak ditemukan anomali eksekusi proses di luar direktori aman.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = ProcessGhostSentinel()
    sentinel.execute_audit()
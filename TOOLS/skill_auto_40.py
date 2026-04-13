# auto_40
import subprocess
import json
import os
from datetime import datetime

class IPCPipeSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ipc_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_named_pipes(self):
        print(f"[IPC_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PowerShell untuk melist named pipes yang tersedia di root
            cmd = 'powershell -Command "Get-ChildItem \\\\.\\pipe\\"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_pipes(self, raw_output):
        anomalies = []
        # Pola umum pipe yang mencurigakan (Cobalt Strike, meterpreter, atau string acak)
        suspicious_patterns = ["msagent_", "postex_", "status_", "psexec", "isatp"]
        
        lines = raw_output.strip().splitlines()
        for line in lines:
            pipe_name = line.strip().lower()
            if not pipe_name:
                continue
                
            # Heuristik: Nama pipe yang mengandung pattern malware umum atau string hex acak panjang
            is_suspicious = any(p in pipe_name for p in suspicious_patterns)
            
            # Deteksi pipe dengan nama acak (panjang karakter tinggi tanpa vokal)
            if is_suspicious or len(pipe_name) > 30:
                anomalies.append({
                    "pipe_name": pipe_name,
                    "risk": "SUSPICIOUS_PATTERN_OR_LENGTH"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_named_pipes()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit IPC: {raw_data}")
            return

        threats = self.analyze_pipes(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "detected_pipes": threats,
            "total_pipes_found": len(raw_data.splitlines())
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] IPC Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Named Pipe mencurigakan aktif: {t['pipe_name']}")
        else:
            print("[SAFE] Tidak ada anomali komunikasi Named Pipe yang terdeteksi.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = IPCPipeSentinel()
    sentinel.execute_audit()
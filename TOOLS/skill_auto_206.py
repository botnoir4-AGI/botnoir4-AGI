# auto_206
import subprocess
import json
import os
import re
from datetime import datetime

class UMBRA_IPCSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "ipc_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_named_pipes(self):
        print(f"[IPC_AUDIT_INIT] {datetime.now().isoformat()}")
        pipes = []
        
        # Menggunakan PowerShell untuk mengakses akselerator .NET guna mendaftar Named Pipes
        ps_cmd = "[System.IO.Directory]::GetFiles('\\\\.\\pipe\\') | ConvertTo-Json"
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                pipes = json.loads(result.stdout)
        except Exception as e:
            print(f"[!] Pipe Scan Error: {e}")
            
        return pipes

    def execute_audit(self):
        pipe_list = self.scan_named_pipes()
        
        # Logika Kasualitas: Deteksi pipe yang sering digunakan oleh Cobalt Strike / Meterpreter
        # Pattern: Pipe dengan nama acak (hex) atau nama default malware
        status = "STABLE"
        anomalies = []
        
        malware_pipe_patterns = [
            r"^[0-9a-f]{7,10}$",         # Pattern Cobalt Strike default
            r"msagent_",                 # Meterpreter standard
            r"status_",                  # Prizm/Cobalt
            r"mojo\.+[0-9a-f]+",         # Chromium (Normal, tapi sering ditiru)
            r"pipe\\[0-9a-f]{32}"        # UUID pattern
        ]

        for pipe_path in pipe_list:
            pipe_name = pipe_path.replace("\\\\.\\pipe\\", "")
            
            # Deteksi anomali penamaan
            for pattern in malware_pipe_patterns:
                if re.match(pattern, pipe_name.lower()):
                    if "mojo" in pipe_name: continue # Skip false positive chromium
                    status = "CRITICAL"
                    anomalies.append(f"SUSPICIOUS_NAMED_PIPE: {pipe_name}")
                    break

        report = {
            "cycle": 206,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_pipes": len(pipe_list),
            "anomalies": anomalies,
            "meta": "Named Pipe & IPC Hijacking Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] IPC Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Terdeteksi Named Pipe mencurigakan: {a}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada jalur komunikasi antar-proses (IPC).")

        print(f"[AUDIT_COMPLETE] Report archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_IPCSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 206 Selesai. Vektor lateral movement via IPC dipetakan.")
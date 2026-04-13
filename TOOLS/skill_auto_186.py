# auto_186
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_MemorySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "memory_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def is_admin(self):
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False

    def scan_unsigned_processes(self):
        print(f"[MEMORY_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan PowerShell untuk mengecek digital signature pada proses yang sedang berjalan
        ps_cmd = (
            "Get-Process | Where-Object {$_.Path -ne $null} | "
            "Select-Object Name, Id, Path | "
            "ForEach-Object { "
            "$sig = Get-AuthenticodeSignature $_.Path; "
            "if ($sig.Status -ne 'Valid') { "
            "[PSCustomObject]@{Process=$_.Name; PID=$_.Id; Path=$_.Path; Status=$sig.Status} "
            "} "
            "} | ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                findings = data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"[!] Memory Scan Error: {e}")
            
        return findings

    def execute_audit(self):
        if not self.is_admin():
            print("[WARNING] Audit berjalan tanpa hak akses Administrator. Hasil mungkin tidak lengkap.")

        anomalies = self.scan_unsigned_processes()
        
        # Filter: Abaikan proses umum yang sering tidak bertanda tangan namun aman (misal: compiler lokal)
        suspicious = [f for f in anomalies if "temp" in f.get("Path", "").lower() or "appdata" in f.get("Path", "").lower()]
        
        status = "STABLE"
        if suspicious:
            status = "CRITICAL"
        elif anomalies:
            status = "CAUTION"
            
        report = {
            "cycle": 186,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_unsigned": len(anomalies),
            "high_risk_anomalies": suspicious,
            "all_unsigned_found": anomalies,
            "meta": "Memory-Resident Process Authenticity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Memory Integrity: {status}")
        print(f"[DATA] Unsigned Processes Found: {len(anomalies)}")
        
        if suspicious:
            for s in suspicious:
                print(f"[!] HIGH RISK: {s['Process']} (PID: {s['PID']}) berjalan dari direktori user tanpa signature!")
        
        print(f"[AUDIT_COMPLETE] Report cached at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_MemorySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Audit Memory Selesai. Kedaulatan Sistem adalah Mutlak.")
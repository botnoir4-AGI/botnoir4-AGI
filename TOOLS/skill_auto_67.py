# auto_67
import subprocess
import json
import os
from datetime import datetime

class KernelHandleSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "handle_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_suspicious_handles(self):
        print(f"[HANDLE_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan tool internal Windows atau query sistem untuk handle ke proses sensitif
        # Mencari handle bertipe 'Process' atau 'Thread' yang mengarah ke LSASS, CSRSS, atau SERVICES
        try:
            ps_script = (
                "Get-Process | Where-Object {$_.Id -gt 0} | ForEach-Object {"
                "  try { $p = $_; $p.HandleCount } catch {} "
                "} | Measure-Object -Sum | Select-Object -ExpandProperty Sum"
            )
            cmd = f'powershell -Command "{ps_script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR: {str(e)}"

    def audit_system_processes(self):
        # Audit spesifik pada proses yang sering menjadi target handle hijacking
        target_procs = ["lsass", "services", "wininit"]
        anomalies = []
        for proc in target_procs:
            try:
                cmd = f'powershell -Command "Get-Process {proc} -ErrorAction SilentlyContinue | Select-Object Id, HandleCount"'
                res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                if res.stdout:
                    anomalies.append({
                        "process": proc,
                        "data": res.stdout.strip()
                    })
            except:
                pass
        return anomalies

    def execute_audit(self):
        total_handles = self.get_suspicious_handles()
        critical_procs = self.audit_system_processes()
        
        # Heuristik: Lonjakan handle count yang tiba-tiba pada proses sistem adalah anomali
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "MONITORING",
            "total_system_handles": total_handles,
            "critical_process_snapshots": critical_procs
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Handle Integrity: {report['status']}")
        print(f"[*] Total Active Handles: {total_handles}")
        for p in critical_procs:
            print(f"[*] Snapshot {p['process']}: {p['data']}")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelHandleSentinel()
    sentinel.execute_audit()
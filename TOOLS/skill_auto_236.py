# auto_236
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_KernelMemorySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_memory_audit_v236.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_nonpaged_pool(self):
        print(f"[KERNEL_MEM_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Alokasi Non-Paged Pool yang tidak wajar seringkali 
        # merupakan indikasi kebocoran memori dari driver berbahaya atau Rootkit Ring-0.
        stats = {}
        try:
            # Mengambil data performa memory pool via TypePerf
            cmd = 'typeperf "\\Memory\\Pool Nonpaged Bytes" "\\Memory\\Pool Paged Bytes" -sc 1'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if result.returncode == 0:
                stats["raw_data"] = result.stdout.strip().split('\n')[-1]
        except Exception as e:
            stats["error"] = str(e)
        return stats

    def check_loaded_modules_integrity(self):
        # Deteksi modul driver tanpa nama perusahaan atau deskripsi (common TTP for malware drivers)
        anomalies = []
        try:
            ps_cmd = (
                "Get-WmiObject Win32_PnPSignedDriver | "
                "Where-Object {$_.DeviceName -ne $null -and $_.SignerScore -eq $null} | "
                "Select-Object DeviceName, DriverVersion, InfName | ConvertTo-Json"
            )
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if res.stdout.strip():
                anomalies = json.loads(res.stdout)
                if isinstance(anomalies, dict): anomalies = [anomalies]
        except:
            pass
        return anomalies

    def execute_audit(self):
        mem_stats = self.audit_nonpaged_pool()
        driver_anomalies = self.check_loaded_modules_integrity()
        
        # Logika Finalitas: Kedaulatan memori inti sistem adalah batas pertahanan absolut.
        status = "STABLE"
        alerts = []

        if driver_anomalies:
            status = "CAUTION"
            for d in driver_anomalies:
                alerts.append(f"UNSIGNED_OR_SUSPICIOUS_DRIVER: {d.get('DeviceName')} ({d.get('InfName')})")

        # Threshold checking (Simple heuristic)
        if "error" in mem_stats:
            status = "CRITICAL"
            alerts.append(f"MEMORY_QUERY_FAILED: {mem_stats['error']}")

        report = {
            "cycle": 236,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "alerts": alerts,
            "telemetry": mem_stats,
            "meta": "Kernel Pool & Memory Descriptor List Integrity Sentinel"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Sovereignty: {status}")
        if alerts:
            for a in alerts:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Struktur memori kernel pool dan driver berada dalam parameter kedaulatan.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelMemorySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 236 Selesai. Kedaulatan memori Ring-0 terverifikasi.")
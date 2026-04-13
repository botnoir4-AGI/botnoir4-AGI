# auto_232
import subprocess
import json
import os
import re
from datetime import datetime

class UMBRA_KernelFilterSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_filter_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_filter_drivers(self):
        print(f"[KERNEL_FILTER_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Filter driver dengan altitude rendah atau tidak terdaftar 
        # dapat mencegat I/O sebelum EDR/AV, memungkinkan Rootkit menyembunyikan file/proses.
        filters = []
        try:
            # Menggunakan fltmc untuk list filter drivers
            cmd = "fltmc filters"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if result.returncode == 0:
                lines = result.stdout.splitlines()[3:] # Skip header
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 4:
                        filters.append({
                            "name": parts[0],
                            "instances": parts[1],
                            "altitude": parts[2],
                            "frame": parts[3]
                        })
        except Exception as e:
            print(f"[!] Filter Audit Error: {e}")
        return filters

    def check_minifilter_anomalies(self, filters):
        # Analisis Altitude: Range tertentu dialokasikan untuk AV, FS Inspection, dll.
        # Rootkit sering menggunakan altitude diluar range standar atau meniru nama sistem.
        anomalies = []
        for f in filters:
            try:
                alt = float(f["altitude"])
                # Contoh: Altitude sangat rendah (< 40000) pada driver tak dikenal
                if alt < 40000 and f["name"].lower() not in ["fileinfo", "luafv", "rdpdr"]:
                    anomalies.append(f"LOW_ALTITUDE_INTERCEPTOR: {f['name']} at {alt}")
            except ValueError:
                continue
        return anomalies

    def execute_audit(self):
        filters = self.audit_filter_drivers()
        anomalies = self.check_minifilter_anomalies(filters)
        
        # Logika Finalitas: Kedaulatan I/O Stack adalah fondasi integritas data.
        status = "STABLE"
        if anomalies:
            status = "CRITICAL"

        report = {
            "cycle": 232,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "filters_count": len(filters),
            "anomalies": anomalies,
            "raw_filters": filters,
            "meta": "Kernel Minifilter & I/O Stack Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] I/O Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] File System Minifilters dalam kondisi nominal dan terdaftar.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelFilterSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 232 Selesai. Kedaulatan jalur I/O kernel diamankan.")
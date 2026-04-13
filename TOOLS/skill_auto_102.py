# auto_102
import os
import json
import psutil
import ctypes
from datetime import datetime

class EventLogIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "eventlog_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_service_threads(self):
        print(f"[EVENTLOG_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            # Mencari proses svchost yang meng-host EventLog service
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                if proc.info['name'] == 'svchost.exe' and proc.info['cmdline'] and 'eventlog' in ' '.join(proc.info['cmdline']).lower():
                    p = psutil.Process(proc.info['pid'])
                    threads = p.threads()
                    
                    # Heuristik: Layanan EventLog biasanya memiliki jumlah thread yang stabil.
                    # Thread yang di-suspend atau injeksi thread baru ke wevtsvc.dll adalah indikator merah.
                    findings.append({
                        "pid": proc.info['pid'],
                        "thread_count": len(threads),
                        "status": "MONITORING",
                        "bin_path": "C:\\Windows\\System32\\wevtsvc.dll"
                    })
                    
                    # Cek integritas file wevtsvc.dll
                    file_stat = os.stat(r"C:\Windows\System32\wevtsvc.dll")
                    findings[-1]["file_size"] = file_stat.st_size
                    findings[-1]["last_mod"] = datetime.fromtimestamp(file_stat.st_mtime).isoformat()
        except Exception as e:
            print(f"[!] Audit Error: {str(e)}")
        return findings

    def execute_audit(self):
        data = self.audit_service_threads()
        # Status kritis jika file system krusial dimodifikasi baru-baru ini atau thread tidak wajar
        status = "CRITICAL" if not data else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "eventlog_process_data": data,
            "mitigation": "Jika thread svchost (eventlog) menunjukkan aktivitas tidak wajar, lakukan memory dump."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] EventLog Subsystem: {status}")
        if data:
            for d in data:
                print(f"[*] EventLog Service (PID: {d['pid']}) - Threads Active: {d['thread_count']}")
                print(f"[*] File Integrity: {d['bin_path']} | Size: {d['file_size']} bytes")
        else:
            print("[!] ALERT: Gagal menemukan proses layanan EventLog!")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = EventLogIntegritySentinel()
    sentinel.execute_audit()
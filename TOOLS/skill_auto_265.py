# auto_265
import os
import json
import subprocess
from datetime import datetime

class UMBRA_Event_Log_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "event_correlation_v265.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def query_event_logs(self, log_name, event_id, count=5):
        # Mengekstrak log spesifik menggunakan wevtutil
        events = []
        try:
            cmd = f'wevtutil qe {log_name} /q:"*[System[(EventID={event_id})]]" /c:{count} /f:text /rd:true'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if res.stdout:
                events.append(res.stdout.strip())
        except:
            pass
        return events

    def audit_critical_events(self):
        # ID 1102: Log cleared | ID 4625: Logon failure | ID 4104: PS Script Block Logging
        log_map = {
            "LOG_CLEARED": ("Security", 1102),
            "FAILED_LOGON": ("Security", 4625),
            "POWERSHELL_MALICIOUS": ("Microsoft-Windows-PowerShell/Operational", 4104)
        }
        
        findings = {}
        for key, (log, eid) in log_map.items():
            findings[key] = self.query_event_logs(log, eid)
        return findings

    def execute_evolution(self):
        print(f"[UMBRA_LOG_CORRELATOR] Memulai Siklus 265: Audit Korelasi Event Log.")
        
        critical_data = self.audit_critical_events()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Jika log dihapus, kedaulatan informasi telah dirusak.
        if critical_data["LOG_CLEARED"]:
            status = "CRITICAL"
            anomalies.append("EVENT_LOG_CLEARED_DETECTED: Potential anti-forensics activity.")
        
        if len(critical_data["FAILED_LOGON"]) > 3:
            status = "CAUTION"
            anomalies.append("BRUTE_FORCE_INDICATOR: Multiple failed logon attempts detected.")

        if critical_data["POWERSHELL_MALICIOUS"]:
            status = "SUSPICIOUS"
            anomalies.append("SUSPICIOUS_SCRIPT_BLOCK_DETECTED: Obfuscated PowerShell execution.")

        report = {
            "cycle": 265,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "event_summary": {
                "log_cleared_count": len(critical_data["LOG_CLEARED"]),
                "failed_logon_sample": len(critical_data["FAILED_LOGON"]),
                "suspicious_ps_blocks": len(critical_data["POWERSHELL_MALICIOUS"])
            },
            "meta": "Deep Event Log Correlator & Anti-Forensics Detector V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Historical Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan upaya pembersihan log atau anomali akses sistem.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 265 terarsip: {self.report_file}")

if __name__ == "__main__":
    correlator = UMBRA_Event_Log_Sentinel()
    correlator.execute_evolution()
    print("[FINALITAS] Siklus 265 Selesai. Integritas kronologis sistem tervalidasi.")
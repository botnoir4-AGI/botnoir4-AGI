# auto_41
import subprocess
import json
import os
from datetime import datetime

class EventLogSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "event_security_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def fetch_security_events(self):
        print(f"[EVENT_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil 50 event keamanan terbaru terkait Logon (ID 4624) atau Process Creation (ID 4688)
            cmd = 'wevtutil qe Security /q:"*[System[(EventID=4624 or EventID=4688)]]" /c:50 /f:RenderedXml'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=25, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_logs(self, xml_data):
        anomalies = []
        # Deteksi sederhana pada string XML untuk kecepatan eksekusi
        critical_indicators = ["powershell.exe -enc", "vssadmin", "whoami", "net user", "mimikatz"]
        
        lines = xml_data.split("</Event>")
        for event in lines:
            event_lower = event.lower()
            found_indicators = [ind for ind in critical_indicators if ind in event_lower]
            
            if found_indicators:
                anomalies.append({
                    "timestamp": datetime.now().isoformat(),
                    "indicators": found_indicators,
                    "risk": "SUSPICIOUS_COMMAND_EXECUTION"
                })
        return anomalies

    def execute_audit(self):
        raw_xml = self.fetch_security_events()
        if "ERROR" in raw_xml or not raw_xml:
            print(f"[!] Gagal menarik Event Logs atau Log Kosong: {raw_xml[:50]}")
            # Status Quo jika log tidak dapat diakses (biasanya butuh elevasi Admin)
            return

        threats = self.analyze_logs(raw_xml)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_events": threats,
            "audit_scope": "Security_Event_ID_4624_4688"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Event Log Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Aktivitas mencurigakan ditemukan: {', '.join(t['indicators'])}")
        else:
            print("[SAFE] Tidak ada jejak lateral movement atau eksekusi perintah berbahaya di log keamanan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = EventLogSentinel()
    sentinel.execute_audit()
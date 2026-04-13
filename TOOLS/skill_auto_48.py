# auto_48
import os
import json
import re
from datetime import datetime

class PowerShellHistorySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ps_history_audit.json")
        self.user_profile = os.environ.get('APPDATA')
        self.history_path = os.path.join(
            self.user_profile, 
            r"Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt"
        )
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_history(self):
        print(f"[PS_HISTORY_INIT] {datetime.now().isoformat()}")
        anomalies = []
        
        # Indikator aktivitas berbahaya dalam baris perintah
        dangerous_patterns = [
            r"-enc", r"-encodedcommand", r"iex\s*\(", r"invoke-expression",
            r"net\.webclient", r"downloadstring", r"bitstransfer",
            r"base64", r"hidden", r"windowstyle\s+hidden"
        ]

        if os.path.exists(self.history_path):
            try:
                with open(self.history_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                    # Periksa 100 baris terakhir untuk efisiensi
                    recent_lines = lines[-100:] if len(lines) > 100 else lines
                    
                    for line in recent_lines:
                        line = line.strip().lower()
                        for pattern in dangerous_patterns:
                            if re.search(pattern, line):
                                anomalies.append({
                                    "command": line[:200], # Potong jika terlalu panjang
                                    "pattern_matched": pattern,
                                    "timestamp": datetime.now().isoformat()
                                })
                                break
                return anomalies
            except Exception as e:
                return [{"error": str(e)}]
        else:
            return [{"status": "HISTORY_FILE_NOT_FOUND"}]

    def execute_audit(self):
        findings = self.audit_history()
        
        # Validasi apakah temuan mengandung error atau pola berbahaya nyata
        threats = [f for f in findings if "pattern_matched" in f]
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "history_path": self.history_path,
            "detected_anomalies": threats,
            "total_inspected": len(findings)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] PowerShell Execution Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Perintah PowerShell mencurigakan: {t['command']}")
        else:
            print("[SAFE] Tidak ditemukan eksekusi PowerShell berbahaya di riwayat terbaru.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = PowerShellHistorySentinel()
    sentinel.execute_audit()
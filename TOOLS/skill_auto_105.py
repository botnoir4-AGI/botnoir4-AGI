# auto_105
import winreg
import json
import os
from datetime import datetime

class COMPersistenceSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_hijack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_url_protocols(self):
        print(f"[COM_PROTOCOL_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "") as hkcr:
                i = 0
                while True:
                    try:
                        key_name = winreg.EnumKey(hkcr, i)
                        if len(key_name) < 3: # Skip short extensions
                            i += 1
                            continue
                            
                        with winreg.OpenKey(hkcr, key_name) as subkey:
                            try:
                                # Cek jika ini adalah URL Protocol
                                winreg.QueryValueEx(subkey, "URL Protocol")
                                with winreg.OpenKey(subkey, r"shell\open\command") as cmdkey:
                                    cmd, _ = winreg.QueryValueEx(cmdkey, "")
                                    # Heuristik: Cari handler yang menjalankan skrip atau biner di luar path standar
                                    if any(ext in cmd.lower() for ext in [".ps1", ".vbs", ".tmp", "appdata"]):
                                        findings.append({
                                            "protocol": key_name,
                                            "command": cmd,
                                            "risk": "SUSPICIOUS_URL_HANDLER"
                                        })
                            except WindowsError:
                                pass
                        i += 1
                    except OSError:
                        break
        except Exception as e:
            print(f"[!] Registry Error: {str(e)}")
        return findings

    def execute_audit(self):
        anomalies = self.scan_url_protocols()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "audit_type": "URL Protocol & COM Hijacking Discovery"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Protocol Handler Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Hijack Candidate terdeteksi pada protokol '{a['protocol']}': {a['command']}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada URL Protocol Handlers.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = COMPersistenceSentinel()
    sentinel.execute_audit()
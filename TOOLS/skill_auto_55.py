# auto_55
import subprocess
import json
import os
from datetime import datetime

class IFEOSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "ifeo_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_ifeo_entries(self):
        print(f"[IFEO_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil daftar subkey IFEO yang memiliki nilai 'Debugger'
            # Ini adalah indikator utama pengalihan eksekusi proses.
            cmd = 'reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options" /s /v Debugger'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_ifeo(self, raw_data):
        anomalies = []
        if "HKEY_LOCAL_MACHINE" not in raw_data:
            return []

        # Memisahkan output berdasarkan entri Registry
        blocks = raw_data.split("HKEY_LOCAL_MACHINE")
        for block in blocks:
            if "Debugger" in block:
                lines = block.strip().splitlines()
                path = lines[0] if lines else "Unknown Path"
                debugger_val = ""
                for line in lines:
                    if "Debugger" in line:
                        debugger_val = line.split("REG_SZ")[-1].strip()
                
                # Heuristik: Tandai jika debugger mengarah ke folder user, temp, atau script host
                suspicious_locs = ["temp", "appdata", "downloads", "powershell", "wscript", "cscript", "cmd.exe"]
                is_suspicious = any(loc in debugger_val.lower() for loc in suspicious_locs)
                
                if is_suspicious or debugger_val:
                    anomalies.append({
                        "registry_key": f"HKLM{path}",
                        "debugger_target": debugger_val,
                        "risk": "HIGH_PROCESS_HIJACK_POTENTIAL"
                    })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_ifeo_entries()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit IFEO: {raw_output}")
            return

        threats = self.analyze_ifeo(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "STABLE",
            "detected_injections": threats,
            "raw_summary": "No Debugger keys found" if not threats else f"Found {len(threats)} keys"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Image File Execution Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Hijack Terdeteksi pada {t['registry_key']} -> Menjalankan: {t['debugger_target']}")
        else:
            print("[SAFE] Tidak ditemukan pengalihan proses melalui entri Debugger IFEO.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = IFEOSentinel()
    sentinel.execute_audit()
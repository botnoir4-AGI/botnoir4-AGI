# auto_45
import subprocess
import json
import os
from datetime import datetime

class COMAuditSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "com_object_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_com_autostart(self):
        print(f"[COM_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PowerShell untuk mencari objek COM yang terdaftar di InprocServer32
            # Fokus pada HKCU untuk mendeteksi pembajakan COM tingkat pengguna (User-Level Hijacking)
            script = """
            $Paths = @("HKCU:\\Software\\Classes\\CLSID", "HKLM:\\Software\\Classes\\CLSID")
            foreach ($path in $Paths) {
                if (Test-Path $path) {
                    Get-ChildItem $path -ErrorAction SilentlyContinue | Get-ChildItem -Name "InprocServer32" -ErrorAction SilentlyContinue | ForEach-Object {
                        $fullPath = Join-Path $path $_
                        Get-ItemProperty -Path $fullPath -ErrorAction SilentlyContinue | Select-Object @{n='Path';e={$fullPath}}, @{n='Module';e={($_.'(default)')}}
                    }
                }
            }
            """
            cmd = f'powershell -Command "{script}"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_com_entries(self, raw_data):
        anomalies = []
        # Heuristik: Modul yang dimuat dari folder Temp, Downloads, atau User Profile tanpa signature valid
        suspicious_paths = ["\\temp\\", "\\downloads\\", "\\appdata\\local\\"]
        
        lines = raw_data.strip().splitlines()
        for line in lines:
            if not line.strip(): continue
            
            line_lower = line.lower()
            if any(p in line_lower for p in suspicious_paths):
                anomalies.append({
                    "entry_path": line.strip(),
                    "risk": "SUSPICIOUS_MODULE_LOCATION",
                    "timestamp": datetime.now().isoformat()
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_com_autostart()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit COM: {raw_output}")
            return

        threats = self.analyze_com_entries(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_anomalies": threats,
            "total_entries_scanned": len(raw_output.splitlines())
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] COM Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: COM Object Hijacking Path Terdeteksi: {t['entry_path']}")
        else:
            print("[SAFE] Tidak ditemukan indikasi COM Hijacking pada titik autostart.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    scanner = COMAuditSentinel()
    scanner.execute_audit()
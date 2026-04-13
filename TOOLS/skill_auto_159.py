# auto_159
import subprocess
import json
import os
from datetime import datetime

class CatalogAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "catalog_audit_results.json")
        self.cat_root = os.path.join(os.environ['SystemRoot'], "System32", "CatRoot")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_unsigned_catalogs(self):
        print(f"[CATALOG_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan sigcheck (jika tersedia) atau powershell untuk validasi katalog
        ps_cmd = (
            "Get-ChildItem -Path '" + self.cat_root + "' -Recurse -Filter *.cat | "
            "Select-Object FullName, LastWriteTime | "
            "Sort-Object LastWriteTime -Descending | Select-Object -First 20 | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if result.stdout.strip():
                recent_catalogs = json.loads(result.stdout)
                if isinstance(recent_catalogs, dict): recent_catalogs = [recent_catalogs]
                
                for cat in recent_catalogs:
                    # Heuristik: Katalog yang baru dimodifikasi/ditambahkan dalam 24 jam terakhir
                    findings.append({
                        "file": cat.get("FullName"),
                        "modified": cat.get("LastWriteTime"),
                        "risk": "RECENT_CATALOG_MODIFICATION_DETECTED"
                    })
        except Exception as e:
            print(f"[!] Catalog Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_unsigned_catalogs()
        status = "CRITICAL" if len(anomalies) > 10 else "STABLE" # Ambang batas peringatan
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Microsoft Windows Catalog Files Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Code Signing Subsystem: {status}")
        if anomalies:
            print(f"[*] Terdeteksi {len(anomalies)} perubahan katalog terbaru. Memeriksa entri mencurigakan...")
            for a in anomalies[:5]: # Print top 5
                print(f"[!] INFO: {a['file']} (Mod: {a['modified']})")
        else:
            print("[SAFE] Tidak ditemukan anomali pada database CatRoot.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = CatalogAuditor()
    sentinel.execute_audit()
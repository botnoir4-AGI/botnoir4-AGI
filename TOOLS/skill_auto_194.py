# auto_194
import os
import json
import glob
from datetime import datetime

class UMBRA_BrowserSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "browser_audit_v1.json")
        self.user_profile = os.environ.get('USERPROFILE')
        self.targets = {
            "Chrome": os.path.join(self.user_profile, r"AppData\Local\Google\Chrome\User Data\Default\Extensions"),
            "Edge": os.path.join(self.user_profile, r"AppData\Local\Microsoft\Edge\User Data\Default\Extensions"),
            "Brave": os.path.join(self.user_profile, r"AppData\Local\BraveSoftware\Brave-Browser\User Data\Default\Extensions")
        }
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_extensions(self):
        print(f"[BROWSER_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        for browser, path in self.targets.items():
            if not os.path.exists(path):
                continue
                
            ext_folders = os.listdir(path)
            for ext_id in ext_folders:
                ext_path = os.path.join(path, ext_id)
                if not os.path.isdir(ext_path):
                    continue
                
                # Cari manifest.json di dalam folder versi
                manifest_files = glob.glob(os.path.join(ext_path, "*", "manifest.json"))
                for manifest_path in manifest_files:
                    try:
                        with open(manifest_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            
                        # Analisis Kasualitas: Izin sensitif yang sering disalahgunakan
                        permissions = data.get("permissions", [])
                        is_suspicious = any(p in permissions for p in ["<all_urls>", "tabs", "webRequest", "webRequestBlocking", "storage"])
                        
                        findings.append({
                            "browser": browser,
                            "id": ext_id,
                            "name": data.get("name"),
                            "version": data.get("version"),
                            "permissions": permissions,
                            "suspicious": is_suspicious,
                            "manifest_loc": manifest_path
                        })
                    except Exception as e:
                        continue
        return findings

    def execute_audit(self):
        extensions = self.scan_extensions()
        suspicious_exts = [e for e in extensions if e['suspicious']]
        
        status = "STABLE"
        if len(suspicious_exts) > 10: # Threshold anomali kuantitas
            status = "CAUTION"
        if any("unrecognized" in str(e['name']).lower() for e in suspicious_exts):
            status = "CRITICAL"

        report = {
            "cycle": 194,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_extensions": len(extensions),
            "suspicious_count": len(suspicious_exts),
            "findings": extensions,
            "meta": "Browser Extension Integrity & Permission Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Browser Environment Integrity: {status}")
        print(f"[DATA] Extensions Scanned: {len(extensions)}")
        
        if suspicious_exts:
            for s in suspicious_exts[:5]: # Top 5 suspicious
                print(f"[!] ALERT: {s['browser']} Ext - {s['name']} ({s['id']}) memiliki izin akses URL luas.")
        
        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_BrowserSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 194 Selesai. Vektor eksfiltrasi via browser dalam pengawasan.")
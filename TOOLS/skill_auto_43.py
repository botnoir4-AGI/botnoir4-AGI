# auto_43
import os
import json
from datetime import datetime

class BrowserExtensionSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "browser_audit.json")
        self.user_path = os.path.expanduser("~")
        self.browser_paths = {
            "Chrome": os.path.join(self.user_path, r"AppData\Local\Google\Chrome\User Data\Default\Extensions"),
            "Edge": os.path.join(self.user_path, r"AppData\Local\Microsoft\Edge\User Data\Default\Extensions")
        }
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_extensions(self):
        print(f"[BROWSER_AUDIT_INIT] {datetime.now().isoformat()}")
        audit_results = {}

        for browser, path in self.browser_paths.items():
            audit_results[browser] = []
            if os.path.exists(path):
                try:
                    ext_ids = os.listdir(path)
                    for eid in ext_ids:
                        ext_path = os.path.join(path, eid)
                        # Heuristik: Ambil versi terbaru untuk cek manifest
                        versions = os.listdir(ext_path)
                        if versions:
                            latest_v = versions[-1]
                            manifest_path = os.path.join(ext_path, latest_v, "manifest.json")
                            
                            ext_info = {"id": eid, "name": "Unknown", "permissions": []}
                            if os.path.exists(manifest_path):
                                with open(manifest_path, 'r', encoding='utf-8') as f:
                                    data = json.load(f)
                                    ext_info["name"] = data.get("name", "Unknown")
                                    ext_info["permissions"] = data.get("permissions", [])
                            
                            # Deteksi izin berbahaya (Spyware/Adware indicators)
                            dangerous_perms = ["cookies", "webRequest", "history", "tabs", "<all_urls>"]
                            risk_score = sum(1 for p in dangerous_perms if p in str(ext_info["permissions"]))
                            
                            if risk_score >= 3:
                                ext_info["risk"] = "HIGH"
                                audit_results[browser].append(ext_info)
                except Exception as e:
                    print(f"[!] Error scanning {browser}: {str(e)}")
            else:
                audit_results[browser] = "PATH_NOT_FOUND"

        return audit_results

    def execute_audit(self):
        findings = self.scan_extensions()
        
        threats = []
        for browser, exts in findings.items():
            if isinstance(exts, list):
                for e in exts:
                    if e.get("risk") == "HIGH":
                        threats.append(f"{browser}: {e['name']} ({e['id']}) memiliki izin akses data tinggi.")

        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "SECURE",
            "findings": findings,
            "summary": threats
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Browser Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] {t}")
        else:
            print("[SAFE] Tidak ada ekstensi browser dengan profil risiko tinggi terdeteksi.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = BrowserExtensionSentinel()
    sentinel.execute_audit()
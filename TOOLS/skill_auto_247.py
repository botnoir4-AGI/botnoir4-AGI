# auto_247
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_Vault_Protector:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "vault_integrity_v247.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_windows_vault(self):
        # Memeriksa daftar kredensial yang tersimpan di Windows Vault (Web/Windows Credentials)
        # Logika: Ketersediaan kredensial yang berlebihan meningkatkan profil risiko eksfiltrasi.
        vault_data = []
        try:
            # Menggunakan cmdkey untuk list (hanya nama/target, bukan password)
            cmd = "cmdkey /list"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            for line in res.stdout.splitlines():
                if "Target:" in line:
                    vault_data.append(line.strip())
        except Exception as e:
            vault_data.append(f"VAULT_QUERY_ERROR: {str(e)}")
        return vault_data

    def check_dpapi_masterkeys(self):
        # Memeriksa lokasi MasterKeys DPAPI pengguna
        # Jika direktori ini diakses secara massal, indikasi aktivitas 'mimikatz dpapi::masterkeys'
        dpapi_paths = []
        appdata = os.environ.get('APPDATA')
        if appdata:
            masterkey_path = os.path.join(appdata, r"Microsoft\Protect")
            if os.path.exists(masterkey_path):
                try:
                    for root, dirs, files in os.walk(masterkey_path):
                        for f in files:
                            dpapi_paths.append(os.path.join(root, f))
                except:
                    pass
        return dpapi_paths

    def audit_browser_secrets(self):
        # Mendeteksi keberadaan file database rahasia browser (Common target)
        targets = [
            os.path.join(os.environ.get('LOCALAPPDATA', ''), r"Google\Chrome\User Data\Default\Login Data"),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), r"Microsoft\Edge\User Data\Default\Login Data")
        ]
        found = [t for t in targets if os.path.exists(t)]
        return found

    def execute_evolution(self):
        print(f"[UMBRA_VAULT] Memulai Siklus 247: Audit Kedaulatan Rahasia Statis.")
        
        vault_items = self.audit_windows_vault()
        dpapi_files = self.check_dpapi_masterkeys()
        browser_files = self.audit_browser_secrets()
        
        status = "STABLE"
        anomalies = []

        if len(vault_items) > 15:
            status = "CAUTION"
            anomalies.append(f"HIGH_CREDENTIAL_DENSITY: {len(vault_items)} items in Windows Vault.")

        if browser_files:
            anomalies.append(f"BROWSER_SECRETS_EXPOSED: {len(browser_files)} database(s) present.")

        report = {
            "cycle": 247,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "vault_audit": {
                "total_vault_entries": len(vault_items),
                "dpapi_key_count": len(dpapi_files),
                "browser_databases": browser_files
            },
            "meta": "Windows Vault & DPAPI Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Secret Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Distribusi kredensial statis dalam parameter normal.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 247 terarsip: {self.report_file}")

if __name__ == "__main__":
    protector = UMBRA_Vault_Protector()
    protector.execute_evolution()
    print("[FINALITAS] Siklus 247 Selesai. Kedaulatan rahasia statis dipetakan.")
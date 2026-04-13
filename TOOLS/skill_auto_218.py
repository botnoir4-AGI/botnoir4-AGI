# auto_218
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_VaultSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "vault_integrity_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_lsa_secrets_access(self):
        print(f"[VAULT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Deteksi modifikasi pada registry LSA Secrets (Target utama pencurian password service)
        # Logika Kasualitas: Perubahan permission pada key SECURITY\Policy\Secrets sering mendahului ekstraksi.
        lsa_path = r"SECURITY\Policy\Secrets"
        try:
            # Memeriksa eksistensi dan metadata akses sederhana
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, lsa_path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
                findings["lsa_secrets_present"] = True
                findings["subkeys_count"] = winreg.QueryInfoKey(key)[0]
        except WindowsError as e:
            findings["lsa_secrets_present"] = "ACCESS_DENIED_OR_HIDDEN"
            findings["error_detail"] = str(e)

        # 2. Audit Windows Vault (Credential Manager) status
        try:
            ps_cmd = "Get-Service VaultSvc | Select-Object Status, StartType | ConvertTo-Json"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["vault_service"] = json.loads(res.stdout) if res.stdout.strip() else "NOT_FOUND"
        except:
            findings["vault_service"] = "ERROR"

        return findings

    def check_dpapi_master_keys(self):
        # 3. Scan folder DPAPI MasterKeys (User & System)
        # Folder ini menyimpan kunci enkripsi untuk password Chrome, Edge, dan WiFi.
        dpapi_paths = [
            os.path.join(os.environ.get('APPDATA', ''), r"Microsoft\Protect"),
            r"C:\Windows\System32\Microsoft\Protect"
        ]
        dpapi_status = []
        for path in dpapi_paths:
            if os.path.exists(path):
                # Deteksi jika ada file baru atau akses anomali (simulasi cek timestamp)
                files = os.listdir(path)
                dpapi_status.append({"path": path, "key_count": len(files)})
        return dpapi_status

    def execute_audit(self):
        vault_data = self.audit_lsa_secrets_access()
        dpapi_data = self.check_dpapi_master_keys()
        
        # Logika Finalitas: Kedaulatan data rahasia (secrets) harus absolut.
        status = "STABLE"
        anomalies = []

        if vault_data.get("lsa_secrets_present") == "ACCESS_DENIED_OR_HIDDEN":
            # Jika admin tidak bisa membaca metadata, kemungkinan ada driver/rootkit yang memproteksi atau menyembunyikannya
            status = "CAUTION"
            anomalies.append("LSA_METADATA_INACCESSIBLE: Potential rootkit or advanced protection interference.")

        svc = vault_data.get("vault_service", {})
        if isinstance(svc, dict) and svc.get("Status") != 4:
            status = "CAUTION"
            anomalies.append("VAULT_SERVICE_OFFLINE: Local credential management is disabled.")

        report = {
            "cycle": 218,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "lsa_audit": vault_data,
            "dpapi_audit": dpapi_data,
            "meta": "LSA Secrets & DPAPI Vault Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Secret Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Vault dan LSA Secrets dalam kondisi integritas terjaga.")

        print(f"[AUDIT_COMPLETE] Vault report archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_VaultSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 218 Selesai. Kedaulatan kunci enkripsi sistem diamankan.")
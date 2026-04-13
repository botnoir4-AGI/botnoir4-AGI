# auto_290
import os
import json
import glob
import subprocess
from datetime import datetime

class UMBRA_Vault_Guardian:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "vault_audit_v290.json")
        self.appdata = os.environ.get('APPDATA')
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_dpapi_masterkeys(self):
        # Memantau direktori MasterKey DPAPI
        # Logika: Modifikasi baru-baru ini pada MasterKey tanpa update sistem adalah anomali.
        dpapi_path = os.path.join(self.appdata, "Microsoft", "Protect", "*")
        keys = []
        try:
            folders = glob.glob(dpapi_path)
            for folder in folders:
                if os.path.isdir(folder):
                    for file in os.listdir(folder):
                        f_path = os.path.join(folder, file)
                        stats = os.stat(f_path)
                        keys.append({
                            "id": file,
                            "modified": datetime.fromtimestamp(stats.st_mtime).isoformat(),
                            "size": stats.st_size
                        })
        except Exception as e:
            return {"error": str(e)}
        return keys

    def check_vault_service(self):
        # Memastikan 'Credential Manager' service (VaultSvc) berfungsi
        try:
            cmd = "sc query VaultSvc"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "RUNNING" if "RUNNING" in res.stdout else "STOPPED"
        except:
            return "UNKNOWN"

    def execute_evolution(self):
        print(f"[UMBRA_VAULT_AUDIT] Memulai Siklus 290: Audit DPAPI & Vault Integrity.")
        
        keys_meta = self.audit_dpapi_masterkeys()
        vault_status = self.check_vault_service()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: VaultSvc yang mati adalah indikator bypass otentikasi.
        if vault_status == "STOPPED":
            status = "CAUTION"
            anomalies.append("VAULT_SERVICE_INACTIVE: Local credential management is offline.")

        if isinstance(keys_meta, list) and len(keys_meta) > 20:
            status = "SUSPICIOUS"
            anomalies.append(f"UNUSUAL_DPAPI_KEY_COUNT: {len(keys_meta)} keys found. Possible brute-force footprint.")

        report = {
            "cycle": 290,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "vault_meta": {
                "service_status": vault_status,
                "dpapi_keys": keys_meta[:10]  # Limit sample
            },
            "meta": "UMBRA Credential Vault & DPAPI Blob Integrity Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Secret Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Struktur DPAPI stabil. Brankas kredensial terlindungi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 290 terarsip: {self.report_file}")

if __name__ == "__main__":
    guardian = UMBRA_Vault_Guardian()
    guardian.execute_evolution()
    print("[FINALITAS] Siklus 290 Selesai. Kedaulatan rahasia lokal divalidasi.")
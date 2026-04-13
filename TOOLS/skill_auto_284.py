# auto_284
import os
import json
import subprocess
from datetime import datetime

class UMBRA_LSA_Shield:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "lsa_protection_audit_v284.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_lsa_protection_registry(self):
        # Memeriksa RunAsPPL (Protected Process Light) untuk LSASS
        # KASUALITAS: Tanpa PPL, LSASS rentan terhadap pembacaan memori mentah.
        try:
            path = r"HKLM\SYSTEM\CurrentControlSet\Control\Lsa"
            cmd = f'reg query "{path}" /v RunAsPPL'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ENABLED" if "0x1" in res.stdout else "DISABLED"
        except:
            return "NOT_CONFIGURED"

    def check_credential_guard_status(self):
        # Mengidentifikasi apakah Windows Defender Credential Guard aktif (menggunakan VBS)
        try:
            cmd = "powershell -Command \"(Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root/Microsoft/Windows/DeviceGuard).SecurityServicesConfigured\""
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ACTIVE" if "1" in res.stdout else "INACTIVE"
        except:
            return "UNKNOWN"

    def execute_evolution(self):
        print(f"[UMBRA_LSA_SHIELD] Memulai Siklus 284: Audit Proteksi Kredensial.")
        
        ppl_status = self.audit_lsa_protection_registry()
        cred_guard = self.check_credential_guard_status()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: LSASS tanpa PPL adalah titik lemah fatal dalam kedaulatan identitas.
        if ppl_status == "DISABLED" or ppl_status == "NOT_CONFIGURED":
            status = "CRITICAL"
            anomalies.append("LSA_PPL_PROTECTION_DISABLED: Memory dumping is possible.")
            
        if cred_guard == "INACTIVE":
            if status == "STABLE": status = "CAUTION"
            anomalies.append("CREDENTIAL_GUARD_INACTIVE: Virtualization-based credential isolation is off.")

        report = {
            "cycle": 284,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "identity_protection_meta": {
                "lsa_ppl": ppl_status,
                "credential_guard": cred_guard,
                "target_process": "lsass.exe"
            },
            "meta": "LSASS Protection & PPL Integrity Shield V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Identity Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] LSASS berjalan sebagai Protected Process. Kredensial terisolasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 284 terarsip: {self.report_file}")

if __name__ == "__main__":
    shield = UMBRA_LSA_Shield()
    shield.execute_evolution()
    print("[FINALITAS] Siklus 284 Selesai. Kedaulatan ruang memori kredensial divalidasi.")
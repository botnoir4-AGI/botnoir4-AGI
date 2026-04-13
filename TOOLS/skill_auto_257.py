# auto_257
import subprocess
import json
import os
from datetime import datetime

class UMBRA_Execution_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "execution_policy_audit_v257.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_applocker_status(self):
        # Memeriksa apakah layanan AppLocker (AppIDSvc) aktif
        # Logika: Tanpa kontrol aplikasi, kedaulatan eksekusi bersifat anarki.
        try:
            cmd = "sc query appidsvc"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "RUNNING" if "RUNNING" in res.stdout else "STOPPED"
        except:
            return "UNKNOWN"

    def detect_lolbas_availability(self):
        # Mendeteksi keberadaan biner yang sering disalahgunakan (LOLBAS)
        # Kasualitas: Keberadaan biner ini di jalur yang mudah diakses adalah risiko eksploitasi.
        lolbas_bins = [
            "mshta.exe", "csc.exe", "installutil.exe", 
            "certutil.exe", "bitsadmin.exe", "regsvr32.exe"
        ]
        found = []
        search_paths = [r"C:\Windows\System32", r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319"]
        
        for bin_name in lolbas_bins:
            for path in search_paths:
                full_path = os.path.join(path, bin_name)
                if os.path.exists(full_path):
                    found.append(full_path)
        return found

    def check_wdac_policy(self):
        # Memeriksa status Windows Defender Application Control (WDAC)
        try:
            ps_cmd = "Get-ComputerInfo | Select-Object -ExpandProperty DeviceGuardCodeIntegrityPolicyEnforcementStatus"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            return res.stdout.strip()
        except:
            return "QUERY_FAILED"

    def execute_evolution(self):
        print(f"[UMBRA_EXEC_AUDIT] Memulai Siklus 257: Audit Kebijakan Eksekusi Aplikasi.")
        
        applocker = self.audit_applocker_status()
        lolbas_list = self.detect_lolbas_availability()
        wdac_status = self.check_wdac_policy()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Jika kebijakan WDAC/AppLocker tidak ada, status adalah VULNERABLE.
        if wdac_status == "0" or applocker == "STOPPED":
            status = "VULNERABLE"
            anomalies.append("APPLICATION_CONTROL_DISABLED: No active WDAC/AppLocker policy detected.")

        if len(lolbas_list) > 0:
            # LOLBAS adalah biner sistem, keberadaannya normal tetapi harus diawasi ketat.
            anomalies.append(f"LOLBAS_BINARIES_PRESENT: {len(lolbas_list)} binaries available for LotL attacks.")

        report = {
            "cycle": 257,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "policy_map": {
                "applocker_service": applocker,
                "wdac_enforcement": wdac_status,
                "lolbas_count": len(lolbas_list),
                "lolbas_details": lolbas_list
            },
            "meta": "Application Execution Policy Enforcer & LOLBAS Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Execution Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan eksekusi aplikasi tervalidasi dan berada dalam kontrol.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 257 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Execution_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 257 Selesai. Kedaulatan eksekusi aplikasi diverifikasi.")
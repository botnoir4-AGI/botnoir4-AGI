# auto_228
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_CloudDefSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "cloud_defense_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_defender_cloud_config(self):
        print(f"[CLOUD_DEF_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Mematikan Cloud-Delivered Protection atau MAPS (Microsoft Active Protection Service) 
        # secara drastis menurunkan deteksi terhadap ancaman zero-day.
        findings = {}
        
        # Path Registry Defender Policies
        def_path = r"SOFTWARE\Policies\Microsoft\Windows Defender\Spynet"
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, def_path) as key:
                try:
                    findings["CloudBlockLevel"], _ = winreg.QueryValueEx(key, "CloudBlockLevel")
                    findings["SpyNetReporting"], _ = winreg.QueryValueEx(key, "SpyNetReporting")
                except WindowsError:
                    findings["registry_values"] = "NOT_CONFIGURED_VIA_GPO"
        except WindowsError:
            findings["registry_path"] = "NOT_FOUND"

        # Cek via PowerShell untuk status real-time
        try:
            ps_cmd = "Get-MpPreference | Select-Object MAPSReporting, SubmitSamplesConsent, IsCloudProtectionEnabled | ConvertTo-Json"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["live_preference"] = json.loads(res.stdout) if res.stdout.strip() else "ERROR"
        except:
            findings["live_preference"] = "QUERY_FAILED"

        return findings

    def check_amtso_reachability(self):
        # Deteksi modifikasi file HOSTS atau DNS sinkhole yang memblokir domain AMTSO (Anti-Malware Testing Standards Org)
        # Sering digunakan malware untuk mencegah update signature.
        test_domain = "feature-settings.amtso.org"
        try:
            import socket
            socket.gethostbyname(test_domain)
            return "REACHABLE"
        except:
            return "BLOCKED_OR_NO_INTERNET"

    def execute_audit(self):
        defense_data = self.audit_defender_cloud_config()
        amtso_status = self.check_amtso_reachability()
        
        # Logika Finalitas: Kedaulatan proteksi tidak valid jika jalur intelijen cloud diputus.
        status = "STABLE"
        anomalies = []

        live = defense_data.get("live_preference", {})
        if isinstance(live, dict):
            if live.get("IsCloudProtectionEnabled") is False or live.get("MAPSReporting") == 0:
                status = "CRITICAL"
                anomalies.append("CLOUD_PROTECTION_DISABLED: Real-time intelligence feed is severed.")
            if live.get("SubmitSamplesConsent") == 0:
                anomalies.append("SAMPLE_SUBMISSION_DISABLED: Automated telemetry upload is off.")

        if amtso_status == "BLOCKED_OR_NO_INTERNET":
            status = "CAUTION"
            anomalies.append("AMTSO_REACHABILITY_FAILED: Possible DNS hijacking or network isolation detected.")

        report = {
            "cycle": 228,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "defense_config": defense_data,
            "network_integrity": amtso_status,
            "meta": "Cloud-Delivered Protection & MAPS Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Intelligence Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Jalur intelijen Cloud-Delivered Protection aktif dan stabil.")

        print(f"[AUDIT_COMPLETE] Report archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_CloudDefSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 228 Selesai. Kedaulatan feed intelijen sistem diverifikasi.")
# auto_65
import subprocess
import json
import os
from datetime import datetime

class WinRMSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "winrm_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_winrm_config(self):
        print(f"[WINRM_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengaudit konfigurasi WinRM Service dan Client TrustedHosts
            cmd_service = 'powershell -Command "winrm get winrm/config/service"'
            cmd_client = 'powershell -Command "winrm get winrm/config/client"'
            
            res_service = subprocess.run(cmd_service, capture_output=True, text=True, timeout=20, shell=True)
            res_client = subprocess.run(cmd_client, capture_output=True, text=True, timeout=20, shell=True)
            
            return {
                "service": res_service.stdout.strip(),
                "client": res_client.stdout.strip()
            }
        except Exception as e:
            return {"error": str(e)}

    def analyze_winrm(self, config):
        anomalies = []
        if "error" in config: return anomalies

        # Heuristik: TrustedHosts = * adalah risiko kritis (percaya pada semua host)
        if "TrustedHosts = *" in config.get("client", ""):
            anomalies.append({
                "component": "CLIENT_CONFIG",
                "risk": "INSECURE_TRUSTED_HOSTS",
                "detail": "TrustedHosts set to wildcard (*)"
            })

        # Heuristik: AllowUnencrypted = true memungkinkan pencurian kredensial via sniffing
        if "AllowUnencrypted = true" in config.get("service", ""):
            anomalies.append({
                "component": "SERVICE_CONFIG",
                "risk": "UNENCRYPTED_TRAFFIC_ENABLED",
                "detail": "WinRM service allows unencrypted communication"
            })

        return anomalies

    def execute_audit(self):
        config_data = self.audit_winrm_config()
        threats = self.analyze_winrm(config_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "findings": threats,
            "raw_config": config_data
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Remote Management Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Kerentanan WinRM: {t['risk']} ({t['detail']})")
        else:
            print("[SAFE] Konfigurasi WinRM memenuhi standar kedaulatan sistem.")

        print(f"[AUDIT_COMPLETE] Log tersimpan: {self.log_file}")

if __name__ == "__main__":
    sentinel = WinRMSentinel()
    sentinel.execute_audit()
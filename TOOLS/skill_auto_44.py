# auto_44
import os
import json
import subprocess
from datetime import datetime

class NetworkIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "network_integrity_audit.json")
        self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_hosts_file(self):
        print(f"[HOSTS_AUDIT_INIT] {datetime.now().isoformat()}")
        anomalies = []
        try:
            if os.path.exists(self.hosts_path):
                with open(self.hosts_path, 'r') as f:
                    lines = f.readlines()
                    for line in lines:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            # Deteksi pemblokiran situs security/update atau redirection
                            anomalies.append({
                                "entry": line,
                                "type": "ACTIVE_REDIRECTION_OR_BLOCK"
                            })
            return anomalies
        except Exception as e:
            return [f"ERROR_ACCESSING_HOSTS: {str(e)}"]

    def get_interface_config(self):
        try:
            # Audit DNS Statis pada Interface
            cmd = 'powershell -Command "Get-NetIPConfiguration | Select-Object InterfaceAlias, DNSServer"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_NET_CONFIG: {str(e)}"

    def execute_audit(self):
        hosts_anomalies = self.audit_hosts_file()
        net_config = self.get_interface_config()
        
        # Kasualitas: Jika hosts file berisi lebih dari entri default (localhost)
        is_risky = len(hosts_anomalies) > 0
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if is_risky else "SECURE",
            "hosts_anomalies": hosts_anomalies,
            "network_config_snapshot": net_config,
            "mission": "KEDAULATAN_JARINGAN"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Integrity: {report['status']}")
        if is_risky:
            for a in hosts_anomalies:
                print(f"[!] ENTRI HOSTS MENCURIGAKAN: {a.get('entry')}")
        else:
            print("[SAFE] File hosts bersih. Resolusi DNS standar.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    scanner = NetworkIntegritySentinel()
    scanner.execute_audit()
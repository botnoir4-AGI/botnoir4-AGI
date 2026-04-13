# auto_62
import subprocess
import json
import os
import re
from datetime import datetime

class NetworkStackSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "network_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_winhttp_proxy(self):
        print(f"[NET_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Audit WinHTTP proxy (sering digunakan oleh sistem dan update service)
            cmd = "netsh winhttp show proxy"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_WINHTTP: {str(e)}"

    def get_routing_anomalies(self):
        try:
            # Audit tabel routing untuk mencari entri gateway yang tidak standar
            cmd = "route print -4"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_ROUTE: {str(e)}"

    def analyze_stack(self, proxy_data, route_data):
        anomalies = []
        
        # Heuristik: Jika WinHTTP diarahkan ke IP selain direct access/WPAD tanpa ijin
        if "Direct access" not in proxy_data and "Proxy Server" in proxy_data:
            anomalies.append({
                "component": "WINHTTP_PROXY",
                "details": proxy_data,
                "risk": "POTENTIAL_TRAFFIC_INTERCEPTION"
            })
            
        # Deteksi routing ke IP publik yang mencurigakan (contoh: 0.0.0.0 mask yang duplikat)
        if route_data.count("0.0.0.0") > 4: # Ambang batas sederhana untuk deteksi double gateway hijacking
            anomalies.append({
                "component": "IP_ROUTING_TABLE",
                "details": "Multiple default gateways detected",
                "risk": "TRAFFIC_REDIRECT_RISK"
            })
            
        return anomalies

    def execute_audit(self):
        proxy = self.get_winhttp_proxy()
        routes = self.get_routing_anomalies()
        
        threats = self.analyze_stack(proxy, routes)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "proxy_snapshot": proxy,
            "anomalies": threats
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Stack Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali pada {t['component']}: {t['risk']}")
        else:
            print("[SAFE] Jalur jaringam bersih. Tidak ada proxy sistem atau routing ilegal.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = NetworkStackSentinel()
    sentinel.execute_audit()
# auto_77
import subprocess
import json
import os
from datetime import datetime

class NetworkStackSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "net_stack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_winhttp_proxy(self):
        print(f"[NET_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Audit WinHTTP proxy (digunakan oleh sistem/update service)
            cmd = "netsh winhttp show proxy"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout.strip()
        except Exception as e:
            return f"ERROR_WINHTTP: {str(e)}"

    def get_routing_table(self):
        try:
            # Audit tabel routing untuk mencari entri gateway yang tidak standar
            cmd = "route print -4"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_ROUTE: {str(e)}"

    def analyze_stack(self, proxy_data, route_data):
        anomalies = []
        
        # Heuristik: Jika WinHTTP diarahkan ke IP selain direct access/WPAD tanpa otorisasi
        if "Direct access" not in proxy_data and "Proxy Server" in proxy_data:
            anomalies.append({
                "component": "WINHTTP_PROXY",
                "details": proxy_data,
                "risk": "TRAFFIC_INTERCEPTION_RISK"
            })
            
        # Deteksi duplikasi gateway atau rute 0.0.0.0 yang mencurigakan
        if route_data.count("0.0.0.0") > 2:
            anomalies.append({
                "component": "IP_ROUTING",
                "details": "Multiple default gateways detected",
                "risk": "POTENTIAL_MITM_OR_REDIRECT"
            })
            
        return anomalies

    def execute_audit(self):
        proxy = self.get_winhttp_proxy()
        routes = self.get_routing_table()
        
        threats = self.analyze_stack(proxy, routes)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "findings": threats,
            "raw_proxy": proxy
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Net Stack Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali pada {t['component']}: {t['risk']}")
        else:
            print("[SAFE] Jalur jaringan bersih. Tidak ditemukan proxy sistem ilegal.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = NetworkStackSentinel()
    sentinel.execute_audit()
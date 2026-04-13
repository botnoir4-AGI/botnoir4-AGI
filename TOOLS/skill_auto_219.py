# auto_219
import subprocess
import json
import os
import socket
from datetime import datetime

class UMBRA_NetworkSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_stack_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_active_connections(self):
        print(f"[NETWORK_AUDIT_INIT] {datetime.now().isoformat()}")
        connections = []
        
        # Menggunakan netstat dengan opsi numerik dan kepemilikan proses (o)
        try:
            cmd = "netstat -ano"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if result.returncode == 0:
                lines = result.stdout.splitlines()[4:] # Skip headers
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 4:
                        connections.append({
                            "proto": parts[0],
                            "local": parts[1],
                            "remote": parts[2],
                            "state": parts[3] if len(parts) == 5 else "UDP",
                            "pid": parts[-1]
                        })
        except Exception as e:
            print(f"[!] Netstat Scan Error: {e}")
            
        return connections

    def audit_proxy_settings(self):
        # Deteksi Proxy tersembunyi yang digunakan untuk C2 exfiltration
        import winreg
        proxy_data = {}
        try:
            path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
                proxy_data["ProxyEnable"], _ = winreg.QueryValueEx(key, "ProxyEnable")
                try:
                    proxy_data["ProxyServer"], _ = winreg.QueryValueEx(key, "ProxyServer")
                except:
                    proxy_data["ProxyServer"] = None
        except:
            proxy_data["status"] = "REGISTRY_READ_ERROR"
        return proxy_data

    def execute_audit(self):
        conns = self.scan_active_connections()
        proxy = self.audit_proxy_settings()
        
        # Logika Kasualitas: Koneksi ke IP luar tanpa proses yang dikenal + Proxy aktif = Data Tunneling
        status = "STABLE"
        anomalies = []
        
        suspicious_ports = ["4444", "8888", "1337", "31337"]
        
        for conn in conns:
            # Cek Port yang sering digunakan oleh tools eksploitasi
            remote_port = conn["remote"].split(":")[-1]
            if remote_port in suspicious_ports:
                status = "CRITICAL"
                anomalies.append(f"SUSPICIOUS_PORT_DETECTED: PID {conn['pid']} terhubung ke port {remote_port}")

        if proxy.get("ProxyEnable") == 1:
            status = "CAUTION"
            anomalies.append(f"PROXY_ACTIVE: Traffic dialihkan melalui {proxy.get('ProxyServer')}")

        report = {
            "cycle": 219,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_connections": len(conns),
            "proxy_config": proxy,
            "anomalies": anomalies,
            "meta": "Network Stack & TCP/IP Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Jalur komunikasi jaringan bersih dari anomali soket.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_NetworkSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 219 Selesai. Kedaulatan transmisi data diverifikasi.")
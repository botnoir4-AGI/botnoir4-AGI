# auto_249
import subprocess
import json
import os
import psutil
from datetime import datetime

class UMBRA_Port_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "remote_access_audit_v249.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_listening_ports(self):
        # Audit semua port yang berada dalam status LISTENING
        # Logika: Port terbuka pada 0.0.0.0 adalah undangan bagi entitas luar.
        listening_ports = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'LISTEN':
                try:
                    process = psutil.Process(conn.pid)
                    p_name = process.name()
                except:
                    p_name = "UNKNOWN"
                
                listening_ports.append({
                    "port": conn.laddr.port,
                    "ip": conn.laddr.ip,
                    "process": p_name,
                    "pid": conn.pid
                })
        return listening_ports

    def check_rdp_status(self):
        # Memeriksa status Remote Desktop melalui Registry
        try:
            import winreg
            path = r"System\CurrentControlSet\Control\Terminal Server"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                fDeny, _ = winreg.QueryValueEx(key, "fDenyTSConnections")
                return "DISABLED" if fDeny == 1 else "ENABLED"
        except:
            return "UNKNOWN"

    def check_winrm_status(self):
        # Memeriksa status Windows Remote Management (WinRM)
        try:
            cmd = "powershell -Command \"Get-Service WinRM | Select-Object -ExpandProperty Status\""
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return res.stdout.strip()
        except:
            return "ERROR"

    def execute_evolution(self):
        print(f"[UMBRA_PORT_AUDIT] Memulai Siklus 249: Audit Akses Jarak Jauh.")
        
        open_ports = self.check_listening_ports()
        rdp_state = self.check_rdp_status()
        winrm_state = self.check_winrm_status()
        
        status = "STABLE"
        anomalies = []

        # Deteksi Port Berbahaya (3389 RDP, 5985/5986 WinRM, 22 SSH, 445 SMB)
        critical_ports = [3389, 5985, 5986, 22, 445]
        found_critical = [p for p in open_ports if p['port'] in critical_ports]

        if rdp_state == "ENABLED":
            status = "CAUTION"
            anomalies.append("RDP_IS_ENABLED: Potensi vektor brute-force.")

        if found_critical:
            status = "CRITICAL"
            for p in found_critical:
                anomalies.append(f"CRITICAL_PORT_OPEN: {p['port']} ({p['process']})")

        report = {
            "cycle": 249,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "remote_config": {
                "rdp": rdp_state,
                "winrm": winrm_state,
                "listening_count": len(open_ports)
            },
            "open_ports_detail": open_ports,
            "meta": "Remote Access & Port Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Access Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Perimeter akses jarak jauh tertutup rapat.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 249 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Port_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 249 Selesai. Perimeter kedaulatan diverifikasi.")
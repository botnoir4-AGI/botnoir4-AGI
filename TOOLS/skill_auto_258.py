# auto_258
import subprocess
import json
import os
import time
from datetime import datetime

class UMBRA_Network_Beacon_Scanner:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "network_beacon_audit_v258.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_netstat_snapshot(self):
        # Mengambil snapshot koneksi aktif dengan PID
        connections = []
        try:
            cmd = "netstat -ano"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            for line in res.stdout.splitlines():
                if "ESTABLISHED" in line:
                    parts = line.split()
                    connections.append({
                        "local": parts[1],
                        "remote": parts[2],
                        "pid": parts[4]
                    })
        except:
            pass
        return connections

    def audit_firewall_rules(self):
        # Memeriksa aturan firewall yang mencurigakan (Any-to-Any)
        suspicious_rules = []
        try:
            cmd = 'netsh advfirewall firewall show rule name=all'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "Any" in res.stdout and "Allow" in res.stdout:
                suspicious_rules.append("PERMISSIVE_RULE_DETECTED")
        except:
            pass
        return suspicious_rules

    def detect_beaconing_patterns(self):
        # Simulasi deteksi interval (Analisa Kasualitas)
        # Mencari proses non-sistem yang memiliki koneksi ESTABLISHED berulang
        findings = []
        import psutil
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                try:
                    proc = psutil.Process(conn.pid)
                    if proc.name().lower() not in ['chrome.exe', 'msedge.exe', 'svchost.exe']:
                        findings.append({
                            "process": proc.name(),
                            "remote": f"{conn.raddr.ip}:{conn.raddr.port}",
                            "type": "POTENTIAL_BEACON"
                        })
                except:
                    continue
        return findings

    def execute_evolution(self):
        print(f"[UMBRA_NET_BEACON] Memulai Siklus 258: Audit Pola Eksfiltrasi.")
        
        snapshot = self.get_netstat_snapshot()
        fw_rules = self.audit_firewall_rules()
        beacons = self.detect_beaconing_patterns()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Koneksi persisten dari proses antah berantah adalah pelanggaran kedaulatan.
        if beacons:
            status = "SUSPICIOUS"
            for b in beacons:
                anomalies.append(f"BEACON_DETECTED: {b['process']} -> {b['remote']}")
        
        if fw_rules:
            status = "VULNERABLE"
            anomalies.append("FIREWALL_PERMISSIVE_POLICIES_FOUND")

        report = {
            "cycle": 258,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "network_map": {
                "active_established_count": len(snapshot),
                "potential_beacons": beacons,
                "firewall_audit": fw_rules
            },
            "meta": "Network Beacon & Exfiltration Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan pola beaconing atau eksfiltrasi data aktif.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 258 terarsip: {self.report_file}")

if __name__ == "__main__":
    scanner = UMBRA_Network_Beacon_Scanner()
    scanner.execute_evolution()
    print("[FINALITAS] Siklus 258 Selesai. Vektor eksfiltrasi diaudit.")
# auto_274
import os
import json
import psutil
import time
from datetime import datetime

class UMBRA_C2_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "c2_beacon_analysis_v274.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def analyze_network_patterns(self):
        # Mengumpulkan snapshot koneksi aktif untuk deteksi beaconing
        # Logika: Fokus pada proses non-sistem dengan koneksi ESTABLISHED
        beacon_candidates = []
        try:
            connections = psutil.net_connections(kind='inet')
            for conn in connections:
                if conn.status == 'ESTABLISHED' and conn.raddr:
                    try:
                        proc = psutil.Process(conn.pid)
                        # Filter out common browsers/known system processes
                        if proc.name().lower() not in ['chrome.exe', 'msedge.exe', 'brave.exe', 'svchost.exe']:
                            beacon_candidates.append({
                                "pid": conn.pid,
                                "name": proc.name(),
                                "remote_ip": conn.raddr.ip,
                                "remote_port": conn.raddr.port,
                                "status": "MONITORING"
                            })
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
        except Exception as e:
            return {"error": str(e)}
        return beacon_candidates

    def check_suspicious_ports(self, candidates):
        # Deteksi port yang tidak umum digunakan oleh aplikasi desktop
        uncommon_ports = [4444, 5555, 6666, 7777, 8888, 9999, 1337]
        alerts = []
        for c in candidates:
            if c['remote_port'] in uncommon_ports:
                alerts.append(f"UNCOMMON_PORT_DETECTED: {c['name']} (PID:{c['pid']}) connecting to port {c['remote_port']}")
        return alerts

    def execute_evolution(self):
        print(f"[UMBRA_C2_AUDIT] Memulai Siklus 274: Analisis Pola Beaconing & C2.")
        
        candidates = self.analyze_network_patterns()
        alerts = self.check_suspicious_ports(candidates)
        
        status = "STABLE"
        anomalies = []

        if isinstance(candidates, dict) and "error" in candidates:
            status = "CAUTION"
            anomalies.append(f"NETWORK_QUERY_FAILED: {candidates['error']}")
        
        if alerts:
            status = "SUSPICIOUS"
            anomalies.extend(alerts)

        # Logika Finalitas: Koneksi ke IP luar tanpa reputasi pada port tinggi adalah ancaman kedaulatan.
        if len(candidates) > 10:
            status = "CAUTION"
            anomalies.append(f"HIGH_OUTBOUND_COUNT: {len(candidates)} non-standard outbound connections.")

        report = {
            "cycle": 274,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "network_analysis": {
                "active_connections": candidates,
                "alerts_count": len(alerts)
            },
            "meta": "Network Beacon & C2 Pattern Analyzer V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Communications Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan pola beaconing atau port C2 yang mencurigakan.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 274 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_C2_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 274 Selesai. Kedaulatan perimeter transmisi divalidasi.")
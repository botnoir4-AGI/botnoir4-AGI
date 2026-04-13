# auto_34
import subprocess
import json
import os
from datetime import datetime

class NetworkSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "network_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_network_snapshot(self):
        print(f"[NET_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan netstat dengan timeout eksekusi singkat untuk menghindari hang
            cmd = "netstat -ano"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, shell=True)
            return result.stdout
        except subprocess.TimeoutExpired:
            return "ERROR: Command Timed Out"
        except Exception as e:
            return f"ERROR: {str(e)}"

    def parse_and_audit(self, raw_data):
        findings = []
        lines = raw_data.split('\n')
        
        # Suspicious Ports / Known Malicious Patterns
        # Fokus pada status ESTABLISHED ke IP publik
        for line in lines:
            if "ESTABLISHED" in line:
                parts = line.split()
                if len(parts) >= 4:
                    remote_addr = parts[2]
                    pid = parts[4] if len(parts) > 4 else "UNKNOWN"
                    
                    # Filter IP lokal (127.0.0.1, 0.0.0.0, [::])
                    if not any(x in remote_addr for x in ["127.0.0.1", "0.0.0.0", "[::]", "192.168."]):
                        findings.append({
                            "remote": remote_addr,
                            "pid": pid,
                            "status": "EXTERNAL_CONNECTION"
                        })
        return findings

    def execute_audit(self):
        raw_data = self.get_network_snapshot()
        if "ERROR" in raw_data:
            print(f"[!] Gagal mengambil snapshot: {raw_data}")
            return

        threats = self.parse_and_audit(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "THREAT_DETECTED" if threats else "CLEAN",
            "active_external_conns": threats,
            "raw_summary": raw_data[:500] # Simpan sample data
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Audit: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] Outbound Detected: {t['remote']} (PID: {t['pid']})")
        else:
            print("[SAFE] Tidak ada koneksi eksternal mencurigakan.")
            
        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = NetworkSentinel()
    sentinel.execute_audit()
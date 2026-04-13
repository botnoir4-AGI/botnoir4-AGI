# auto_114
import subprocess
import json
import os
import re
from datetime import datetime

class KerberosSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kerberos_audit_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_kerberos_tickets(self):
        print(f"[KERBEROS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan klist untuk menampilkan tiket Kerberos yang sedang di-cache
            cmd = "klist"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_ACCESSING_KLIST: {str(e)}"

    def parse_tickets(self, raw_data):
        anomalies = []
        # Mencari pola tiket dalam output klist
        # Format umum: End Time: [date] [time]
        ticket_blocks = raw_data.split("#")
        
        for block in ticket_blocks[1:]:
            try:
                # Cari Service Principal Name (Server)
                server_match = re.search(r"Server:\s+(.*)", block)
                end_time_match = re.search(r"End Time:\s+(.*)", block)
                
                if server_match and end_time_match:
                    server = server_match.group(1).strip()
                    end_time_str = end_time_match.group(1).strip()
                    
                    # Heuristik: Jika End Time lebih dari 10 tahun dari sekarang (Indikasi Golden/Silver Ticket)
                    # Catatan: klist format bervariasi, parsing sederhana dilakukan di sini
                    if "203" in end_time_str or "204" in end_time_str or "205" in end_time_str:
                        anomalies.append({
                            "server": server,
                            "end_time": end_time_str,
                            "risk": "ABNORMAL_TICKET_LIFETIME",
                            "context": "Potential Forge Ticket (Silver/Golden Ticket)"
                        })
            except Exception:
                continue
        return anomalies

    def execute_audit(self):
        raw_output = self.get_kerberos_tickets()
        threats = self.parse_tickets(raw_output)
        
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "summary": f"Scanned {raw_output.count('Server:')} active Kerberos tickets."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kerberos Auth Subsystem: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali Tiket Terdeteksi! Server: {t['server']} | Expire: {t['end_time']}")
        else:
            print("[SAFE] Tidak ditemukan anomali pada masa berlaku tiket Kerberos.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KerberosSentinel()
    sentinel.execute_audit()
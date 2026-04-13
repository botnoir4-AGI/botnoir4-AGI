# auto_58
import subprocess
import json
import os
import re
from datetime import datetime

class DNSIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "dns_cache_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_dns_cache(self):
        print(f"[DNS_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Mengambil konten DNS Cache saat ini
            cmd = "ipconfig /displaydns"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_dns_entries(self, raw_data):
        anomalies = []
        # Target audit: Record dengan TTL (Time To Live) yang sangat tinggi 
        # atau alamat IP yang dikenal sebagai sinkhole/C2 node.
        
        # Regex sederhana untuk menangkap Nama Record dan A Record (IP)
        entries = re.findall(r"Record Name\s+\.\s+\.\s+\.\s+:\s+(.+)\s+[\s\S]+?A \(Address\) Record\s+\.\s+:\s+(.+)", raw_data)
        
        suspicious_ips = ["0.0.0.0", "127.0.0.1"] # Kecuali localhost yang sah
        
        for name, ip in entries:
            name = name.strip()
            ip = ip.strip()
            
            # Deteksi: Jika situs publik (google, binance, dll) diarahkan ke loopback atau IP aneh
            if ip in suspicious_ips and "localhost" not in name:
                anomalies.append({
                    "domain": name,
                    "resolved_ip": ip,
                    "risk": "DNS_SINKHOLE_DETECTION",
                    "timestamp": datetime.now().isoformat()
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_dns_cache()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit DNS: {raw_output}")
            return

        threats = self.analyze_dns_entries(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_poisoning": threats,
            "total_records_analyzed": len(re.findall(r"Record Name", raw_output))
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] DNS Cache Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Potensi DNS Hijacking terdeteksi: {t['domain']} -> {t['resolved_ip']}")
        else:
            print("[SAFE] Tidak ditemukan anomali resolusi pada DNS Cache lokal.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = DNSIntegritySentinel()
    sentinel.execute_audit()
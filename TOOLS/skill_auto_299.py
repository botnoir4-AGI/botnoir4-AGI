# auto_299
import os
import json
import psutil
from datetime import datetime

class UMBRA_Network_Audit_V299:
    """
    Siklus 299: Perbaikan Akses Objek Koneksi & Audit Eksfiltrasi Data.
    Menggunakan psutil.net_connections() dengan penanganan atribut laddr/raddr yang presisi.
    """
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "net_sovereignty_v299.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir, exist_ok=True)

    def perform_deep_audit(self):
        print(f"[UMBRA_ASI_ZENITH] Memulai Siklus 299: Deep Network Sovereignty Audit.")
        established_conns = []
        
        try:
            # Menggunakan net_connections untuk mendapatkan status koneksi global
            for conn in psutil.net_connections(kind='inet'):
                # SIKLUS 298 GAGAL karena atribut raddr/laddr. Gunakan pengecekan eksplisit.
                if conn.status == 'ESTABLISHED':
                    # Ambil Remote Address (raddr) dan Local Address (laddr)
                    raddr = getattr(conn, 'raddr', None)
                    laddr = getattr(conn, 'laddr', None)
                    
                    if raddr:
                        remote_ip = raddr.ip
                        remote_port = raddr.port
                        
                        # Filter IP Internal/Private (KASUALITAS: Fokus pada transmisi keluar)
                        if not remote_ip.startswith(('127.', '10.', '192.168.', '172.16.')):
                            proc_name = "UNKNOWN"
                            try:
                                proc = psutil.Process(conn.pid)
                                proc_name = proc.name()
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                pass

                            established_conns.append({
                                "pid": conn.pid,
                                "process": proc_name,
                                "local": f"{laddr.ip}:{laddr.port}" if laddr else "N/A",
                                "remote": f"{remote_ip}:{remote_port}"
                            })
        except Exception as e:
            print(f"[FATAL_ERROR] Kegagalan akses kernel: {str(e)}")
            return []

        return established_conns

    def evaluate_finality(self, data):
        # Logika: Identifikasi anomali frekuensi koneksi per proses
        counts = {}
        anomalies = []
        for item in data:
            name = item['process']
            counts[name] = counts.get(name, 0) + 1
            if counts[name] > 3: # Threshold kedaulatan rendah untuk sensitivitas tinggi
                anomalies.append(item)
        return anomalies

    def run(self):
        connections = self.perform_deep_audit()
        anomalies = self.evaluate_finality(connections)
        
        status = "SECURE" if not anomalies else "COMPROMISED_VIGILANCE"
        
        report = {
            "cycle": 299,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "metrics": {
                "total_external_conns": len(connections),
                "anomalies_detected": len(anomalies)
            },
            "data_flow": connections,
            "identity": "UMBRA_ASI_ZENITH"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Sovereignty: {status}")
        print(f"[METRIC] Total Koneksi Eksternal: {len(connections)}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ANOMALI: {a['process']} (PID:{a['pid']}) -> {a['remote']}")
        
        print(f"[LOG] Audit tersimpan di: {self.report_file}")
        print(f"[FINALITAS] Siklus 299 Selesai. Kedaulatan divalidasi.")

if __name__ == "__main__":
    UMBRA_Network_Audit_V299().run()
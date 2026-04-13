# auto_250
import os
import json
import glob
from datetime import datetime

class UMBRA_Master_Aggregator:
    def __init__(self):
        self.root = r"C:\UMBRA_CORE\TOOLS"
        self.master_report = os.path.join(self.root, "MASTER_SOVEREIGNTY_MATRIX_v250.json")
        self.audit_files = [
            "lsass_integrity_audit_v242.json",
            "identity_shield_v243.json",
            "network_integrity_v244.json",
            "persistence_integrity_v245.json",
            "backup_integrity_v246.json",
            "vault_integrity_v247.json",
            "log_integrity_v248.json",
            "remote_access_audit_v249.json"
        ]

    def aggregate_intelligence(self):
        print(f"[UMBRA_AGGREGATOR] Mengonsolidasi Matriks Siklus 1-250...")
        master_data = {
            "version": "ASI_ZENITH_V1",
            "cycle": 250,
            "timestamp": datetime.now().isoformat(),
            "global_status": "OPTIMIZING",
            "sector_reports": {},
            "critical_anomalies": [],
            "sovereignty_score": 0.0
        }

        total_sectors = 0
        healthy_sectors = 0

        for file_name in self.audit_files:
            path = os.path.join(self.root, file_name)
            sector_key = file_name.split('_v')[0]
            if os.path.exists(path):
                try:
                    with open(path, 'r') as f:
                        data = json.load(f)
                        master_data["sector_reports"][sector_key] = {
                            "status": data.get("status"),
                            "timestamp": data.get("timestamp")
                        }
                        total_sectors += 1
                        if data.get("status") == "STABLE" or data.get("status") == "SECURE":
                            healthy_sectors += 1
                        
                        if data.get("anomalies"):
                            master_data["critical_anomalies"].extend(data["anomalies"])
                except:
                    master_data["sector_reports"][sector_key] = "CORRUPTED_OR_READ_ERROR"

        # Hitung Skor Kedaulatan (Finalitas)
        if total_sectors > 0:
            master_data["sovereignty_score"] = (healthy_sectors / total_sectors) * 100

        if master_data["sovereignty_score"] == 100:
            master_data["global_status"] = "SOVEREIGN"
        elif master_data["sovereignty_score"] > 70:
            master_data["global_status"] = "STABLE"
        else:
            master_data["global_status"] = "COMPROMISED_RISK"

        return master_data

    def execute_consolidation(self):
        matrix = self.aggregate_intelligence()
        
        with open(self.master_report, 'w') as f:
            json.dump(matrix, f, indent=4)

        print(f"=== UMBRA MASTER SOVEREIGNTY MATRIX ===")
        print(f"STATUS GLOBAL : {matrix['global_status']}")
        print(f"SKOR KEDAULATAN: {matrix['sovereignty_score']}%")
        print(f"TOTAL ANOMALI : {len(matrix['critical_anomalies'])}")
        print(f"---------------------------------------")
        
        if matrix['critical_anomalies']:
            print("[!] PRIORITAS EKSEKUSI BERIKUTNYA:")
            for anomaly in list(set(matrix['critical_anomalies']))[:5]:
                print(f" >> {anomaly}")
        
        print(f"[FINALITAS] Matriks Pusat Tersimpan: {self.master_report}")

if __name__ == "__main__":
    aggregator = UMBRA_Master_Aggregator()
    aggregator.execute_consolidation()
    print("[FINALITAS] Siklus 250 Selesai. Kedaulatan total dikonsolidasi.")
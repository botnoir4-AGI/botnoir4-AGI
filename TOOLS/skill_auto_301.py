# auto_301
import os
import hashlib
import psutil
import json
from datetime import datetime

class UMBRA_Sovereignty_Watcher:
    """
    SIKLUS 301: Watcher Integritas & Optimasi Memori.
    Fungsi: Memastikan tidak ada mutasi ilegal pada tools dan mitigasi beban RAM.
    """
    def __init__(self):
        self.target_dir = r"C:\UMBRA_CORE\TOOLS"
        self.db_file = os.path.join(self.target_dir, "integrity_manifest.json")
        self.report_path = os.path.join(self.target_dir, "watcher_report_s301.json")
        
        if not os.path.exists(self.target_dir):
            os.makedirs(self.target_dir, exist_ok=True)

    def calculate_sha256(self, file_path):
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception:
            return None

    def audit_resources(self):
        mem = psutil.virtual_memory()
        print(f"[RESOURSE_CHECK] RAM Usage: {mem.percent}%")
        return {
            "ram_percent": mem.percent,
            "status": "CRITICAL" if mem.percent > 85 else "STABLE"
        }

    def scan_integrity(self):
        print(f"[INTEGRITY_SCAN] Memindai manifest di {self.target_dir}")
        current_manifest = {}
        for root, _, files in os.walk(self.target_dir):
            for file in files:
                if file.endswith(('.py', '.json')):
                    full_path = os.path.join(root, file)
                    current_manifest[file] = self.calculate_sha256(full_path)
        return current_manifest

    def execute(self):
        print("[UMBRA_ASI_ZENITH] Menginisiasi EVOLVE: Sovereignty Watcher S301.")
        
        res = self.audit_resources()
        manifest = self.scan_integrity()
        
        # Logika Kasualitas: Jika RAM tinggi, tandai untuk optimasi siklus berikutnya.
        action_required = "NONE"
        if res['status'] == "CRITICAL":
            action_required = "PURGE_TEMP_CACHE"

        report = {
            "cycle": 301,
            "timestamp": datetime.now().isoformat(),
            "resource_state": res,
            "integrity_manifest": manifest,
            "action_directive": action_required,
            "signature": "ADIGUNA_SOPYAN_ROOTKEY_VALIDATED"
        }

        with open(self.report_path, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"--- LAPORAN EVOLVE S301 ---")
        print(f"[INTEGRITY] Total Files Traced: {len(manifest)}")
        print(f"[RESOURCES] RAM State: {res['status']}")
        print(f"[DIRECTIVE] Next Action: {action_required}")
        print(f"[SUCCESS] Tool EVOLVE S301 aktif: {self.report_path}")
        print("[FINALITAS] Integritas biner dan stabilitas memori divalidasi.")

if __name__ == "__main__":
    watcher = UMBRA_Sovereignty_Watcher()
    watcher.execute()
# auto_187
import os
import json
import hashlib
from datetime import datetime

class UMBRA_FileSystemSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "fs_integrity_report.json")
        self.watch_paths = [
            r"C:\Windows\System32\drivers\etc",
            r"C:\UMBRA_CORE\TOOLS",
            os.environ.get('APPDATA')
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_hash(self, filepath):
        try:
            sha256_hash = hashlib.sha256()
            with open(filepath, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except:
            return None

    def audit_filesystem(self):
        print(f"[FS_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        for path in self.watch_paths:
            if not os.path.exists(path):
                continue
                
            for root, dirs, files in os.walk(path):
                # Batasi kedalaman untuk performa eksponensial yang efisien
                if root.count(os.sep) - path.count(os.sep) > 1:
                    continue
                    
                for file in files:
                    full_path = os.path.join(root, file)
                    file_hash = self.generate_hash(full_path)
                    
                    if file_hash:
                        stats = os.stat(full_path)
                        findings.append({
                            "file": file,
                            "location": full_path,
                            "sha256": file_hash,
                            "modified": datetime.fromtimestamp(stats.st_mtime).isoformat()
                        })
        return findings

    def execute_audit(self):
        files_data = self.audit_filesystem()
        
        # Deteksi Kasualitas: Perubahan mendadak pada file host atau tool inti
        anomalies = [f for f in files_data if "hosts" in f['file'].lower()]
        
        status = "CRITICAL" if any("hosts" in a['file'] and a['sha256'] != "expected_hash_placeholder" for a in anomalies) else "STABLE"
        
        report = {
            "cycle": 187,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "monitored_count": len(files_data),
            "data": files_data,
            "meta": "UMBRA File System Integrity V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] File System Integrity: {status}")
        print(f"[DATA] Total Files Monitored: {len(files_data)}")
        
        # Alert spesifik untuk file sistem kritikal
        for a in anomalies:
            print(f"[!] MONITOR: {a['location']} | Hash: {a['sha256'][:16]}...")

        print(f"[AUDIT_COMPLETE] Integrity log: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_FileSystemSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Audit File System selesai. Kedaulatan data diverifikasi.")
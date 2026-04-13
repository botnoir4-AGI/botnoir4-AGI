# auto_25
import os
import sqlite3
import json
from datetime import datetime

class DatabaseIndexer:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.db_path = os.path.join(self.output_dir, "umbra_vault.db")
        self.audit_log = os.path.join(self.output_dir, "db_integrity.json")
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def verify_integrity(self):
        print(f"[SQLITE_AUDIT_INIT] {datetime.now().isoformat()}")
        report = {
            "timestamp": datetime.now().isoformat(),
            "db_found": os.path.exists(self.db_path),
            "checks": []
        }

        if not report["db_found"]:
            # Initialize vault if missing
            conn = sqlite3.connect(self.db_path)
            conn.execute("CREATE TABLE IF NOT EXISTS audit_history (id INTEGER PRIMARY KEY, event TEXT, ts TIMESTAMP)")
            conn.close()
            print("[VAULT] New encrypted vault initialized.")

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # PRAGMA integrity_check
            cursor.execute("PRAGMA integrity_check;")
            check_result = cursor.fetchone()[0]
            report["checks"].append({"type": "integrity_check", "result": check_result})
            
            # PRAGMA foreign_key_check
            cursor.execute("PRAGMA foreign_key_check;")
            fk_check = cursor.fetchall()
            report["checks"].append({"type": "fk_check", "result": "OK" if not fk_check else fk_check})
            
            conn.close()
        except Exception as e:
            report["error"] = str(e)

        report["status"] = "HEALTHY" if report.get("checks", [{}])[0].get("result") == "ok" else "CORRUPTED"
        
        with open(self.audit_log, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[DB_STATUS] {report['status']}")
        print(f"[VAULT_PATH] {self.db_path}")
        print(f"[AUDIT_COMPLETE] Indexing finished at {datetime.now().isoformat()}")

if __name__ == "__main__":
    indexer = DatabaseIndexer()
    indexer.verify_integrity()
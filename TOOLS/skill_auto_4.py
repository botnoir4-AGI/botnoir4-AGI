# auto_4
# C:\UMBRA_CORE\TOOLS\audit_v1.py
import sqlite3, os
def audit_db():
    try:
        conn = sqlite3.connect('episodic_memory_raw.db')
        count = conn.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
        last = conn.execute("SELECT event_type FROM logs ORDER BY id DESC LIMIT 1").fetchone()
        print(f"AUDIT_SUCCESS: Logs={count} | Last_Event={last[0] if last else 'NONE'}")
    except Exception as e: print(f"AUDIT_FAIL: {e}")
audit_db()

if __name__ == '__main__':
    _r = audit_db()
    if _r is not None:
        print(_r)

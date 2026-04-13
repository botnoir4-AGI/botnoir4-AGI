# auto_279
import os
import json
import ctypes
import subprocess
from datetime import datetime

class UMBRA_AMSI_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "amsi_integrity_audit_v279.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_amsi_dll_integrity(self):
        # Memeriksa keberadaan dan metadata amsi.dll
        # Logika: Jika DLL dimodifikasi di disk, kedaulatan dasar telah runtuh.
        amsi_path = r"C:\Windows\System32\amsi.dll"
        if os.path.exists(amsi_path):
            stats = os.stat(amsi_path)
            return {"exists": True, "size": stats.st_size, "modified": datetime.fromtimestamp(stats.st_mtime).isoformat()}
        return {"exists": False}

    def check_powershell_script_logging(self):
        # Memastikan Script Block Logging (ID 4104) aktif
        # KASUALITAS: Jika log dimatikan, eksekusi skrip menjadi tidak terlihat.
        try:
            path = r"HKLM\Software\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging"
            cmd = f'reg query "{path}" /v EnableScriptBlockLogging'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ENABLED" if "0x1" in res.stdout else "DISABLED"
        except:
            return "NOT_CONFIGURED"

    def execute_evolution(self):
        print(f"[UMBRA_AMSI_AUDIT] Memulai Siklus 279: Audit Integritas Antimalware Scan Interface.")
        
        amsi_meta = self.audit_amsi_dll_integrity()
        ps_logging = self.check_powershell_script_logging()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Script Block Logging yang mati adalah kondisi kritis untuk fileless attack.
        if ps_logging == "DISABLED" or ps_logging == "NOT_CONFIGURED":
            status = "CAUTION"
            anomalies.append("POWERSHELL_LOGGING_DISABLED: Fileless scripts may execute without trace.")

        if not amsi_meta.get("exists"):
            status = "CRITICAL"
            anomalies.append("AMSI_DLL_MISSING: Core antimalware interface is gone.")

        report = {
            "cycle": 279,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "amsi_state": {
                "dll_metadata": amsi_meta,
                "ps_script_block_logging": ps_logging
            },
            "meta": "AMSI Introspection & Script Block Integrity Scanner V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Script Execution Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] AMSI Interface dan Logging PowerShell dalam kondisi optimal.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 279 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_AMSI_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 279 Selesai. Kedaulatan sensor skrip divalidasi.")
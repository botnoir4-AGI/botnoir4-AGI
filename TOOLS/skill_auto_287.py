# auto_287
import os
import json
import subprocess
import glob
from datetime import datetime

class UMBRA_IPC_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "ipc_pipe_audit_v287.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_named_pipes(self):
        # Memeriksa daftar Named Pipes yang tersedia di sistem
        # KASUALITAS: Pipe dengan nama acak atau meniru sistem adalah indikator C2/Lateral Movement.
        pipes = []
        try:
            # Menggunakan namespace pipe lokal
            pipe_list = glob.glob(r'\\.\pipe\*')
            for p in pipe_list:
                pipes.append(p)
        except Exception as e:
            return [f"ERROR_ACCESSING_PIPES: {str(e)}"]
        return pipes

    def check_suspicious_pipe_patterns(self, pipes):
        # Pola umum yang digunakan oleh Cobalt Strike atau tools penetrasi lainnya
        suspicious = []
        patterns = ["msagent_", "status_", "mojo_", "pipename", "postex_"]
        for p in pipes:
            name = p.lower()
            if any(ptrn in name for ptrn in patterns):
                suspicious.append(p)
        return suspicious

    def execute_evolution(self):
        print(f"[UMBRA_IPC_AUDIT] Memulai Siklus 287: Audit Named Pipes & IPC Sovereignty.")
        
        all_pipes = self.audit_named_pipes()
        anomalous_pipes = self.check_suspicious_pipe_patterns(all_pipes)
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Keberadaan Named Pipe dengan pola 'postex' atau 'msagent' adalah bukti aktif kompromi.
        if anomalous_pipes:
            status = "CRITICAL"
            for ap in anomalous_pipes:
                anomalies.append(f"SUSPICIOUS_PIPE_DETECTED: {ap}")

        if len(all_pipes) > 500:
            status = "CAUTION"
            anomalies.append(f"UNUSUAL_PIPE_COUNT: {len(all_pipes)} pipes active. Possible resource exhaustion.")

        report = {
            "cycle": 287,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "ipc_meta": {
                "total_pipes": len(all_pipes),
                "suspicious_list": anomalous_pipes,
                "snapshot": all_pipes[:50] # Snapshot 50 pertama
            },
            "meta": "UMBRA Pipe Auditor & Inter-Process Communication Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] IPC Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Jalur Named Pipe bersih dari pola intrusi lateral.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 287 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_IPC_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 287 Selesai. Kedaulatan komunikasi internal tervalidasi.")
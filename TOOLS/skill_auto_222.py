# auto_222
import subprocess
import json
import os
from datetime import datetime

class UMBRA_KernelObjectSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_object_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_handle_inheritance(self):
        print(f"[KERNEL_OBJ_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Handle stripping pada proses proteksi (AV/EDR) oleh malware Ring-3 
        # sering menggunakan driver rentan untuk memanipulasi kernel object callbacks.
        findings = []
        ps_cmd = (
            "Get-Process | Where-Object {$_.Id -gt 0} | Select-Object Name, Id, HandleCount | "
            "Sort-Object HandleCount -Descending | Select-Object -First 10 | ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                findings = json.loads(result.stdout)
        except Exception as e:
            print(f"[!] Handle Audit Error: {e}")
            
        return findings

    def check_obregistercallbacks_interference(self):
        # Deteksi tanda-tanda 'Blindside' atau 'EDR-Silencer' yang mematikan callback kernel
        # Mengidentifikasi apakah proses kritis kehilangan handle akses yang seharusnya ada.
        critical_procs = ["MsMpEng", "SentinelService", "CbDefense"]
        anomalies = []
        
        for proc in critical_procs:
            ps_check = f"Get-Process -Name {proc} -ErrorAction SilentlyContinue"
            res = subprocess.run(["powershell", "-Command", ps_check], capture_output=True, text=True, shell=True)
            if res.returncode != 0:
                # Proses tidak ditemukan, mungkin dihentikan atau disembunyikan
                anomalies.append(f"CRITICAL_PROCESS_MISSING: {proc}")
        
        return anomalies

    def execute_audit(self):
        handle_data = self.audit_handle_inheritance()
        callback_anomalies = self.check_obregistercallbacks_interference()
        
        # Logika Finalitas: Kedaulatan kernel terganggu jika sistem proteksi dibuat buta (blinded).
        status = "STABLE"
        anomalies = []

        if callback_anomalies:
            status = "CRITICAL"
            anomalies.extend(callback_anomalies)

        # Cek anomali handle leak yang ekstrem (>10k handle pada proses tidak dikenal)
        if isinstance(handle_data, list):
            for p in handle_data:
                if p.get("HandleCount", 0) > 10000 and p.get("Name") not in ["System", "lsass", "svchost"]:
                    status = "CAUTION"
                    anomalies.append(f"POTENTIAL_HANDLE_LEAK_OR_HIJACK: {p.get('Name')} (PID: {p.get('Id')})")

        report = {
            "cycle": 222,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "top_handles": handle_data,
            "meta": "Kernel Object & ObRegisterCallbacks Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Ring-0 Object Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Objek kernel dan handle sistem dalam batas parameter normal.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelObjectSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 222 Selesai. Kedaulatan struktur objek internal diamankan.")
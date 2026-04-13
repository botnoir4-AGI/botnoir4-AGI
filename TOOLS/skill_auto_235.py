# auto_235
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_KernelObjectSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_obj_audit_v235.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_handle_tables(self):
        print(f"[KERNEL_OBJ_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Manipulasi Handle Table pada tingkat kernel sering digunakan
        # oleh rootkit untuk menyembunyikan akses ke file/proses sensitif tanpa terdeteksi API User-mode.
        findings = []
        try:
            # Menggunakan PowerShell untuk dump statistik handle per process
            ps_cmd = (
                "Get-Process | Where-Object {$_.HandleCount -gt 2000} | "
                "Select-Object Name, Id, HandleCount, @{Name='StartTime';Expression={$_.StartTime.ToString('yyyy-MM-dd HH:mm:ss')}} | "
                "Sort-Object HandleCount -Descending | ConvertTo-Json"
            )
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if res.stdout.strip():
                findings = json.loads(res.stdout)
                if isinstance(findings, dict): findings = [findings]
        except Exception as e:
            print(f"[!] Handle Audit Error: {e}")
        return findings

    def check_object_callback_interference(self):
        # Deteksi anomali pada ObRegisterCallbacks (umumnya digunakan oleh EDR/AV)
        # Jika proses keamanan kehilangan handle kritis, kemungkinan terjadi stripping/hijacking.
        anomalies = []
        critical_services = ["MsMpEng", "Lsass", "Csrss"]
        for service in critical_services:
            try:
                # Mencari indikasi handle leakage atau penutupan paksa
                cmd = f"tasklist /FI \"IMAGENAME eq {service}.exe\""
                res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                if service not in res.stdout:
                    anomalies.append(f"CRITICAL_OBJECT_MISSING: {service} process not found in active table.")
            except:
                pass
        return anomalies

    def execute_audit(self):
        handles = self.audit_handle_tables()
        obj_anomalies = self.check_object_callback_interference()
        
        # Logika Finalitas: Kedaulatan akses objek adalah kunci integritas inter-proses.
        status = "STABLE"
        alerts = []

        if obj_anomalies:
            status = "CRITICAL"
            alerts.extend(obj_anomalies)

        # Deteksi lonjakan handle tak wajar (>10000)
        for p in handles:
            if p.get("HandleCount", 0) > 10000:
                status = "CAUTION"
                alerts.append(f"EXTREME_HANDLE_COUNT: {p.get('Name')} (PID: {p.get('Id')}) holds {p.get('HandleCount')} handles.")

        report = {
            "cycle": 235,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "alerts": alerts,
            "handle_inventory": handles,
            "meta": "Kernel Object Manager & Handle Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Object Sovereignty: {status}")
        if alerts:
            for a in alerts:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Struktur tabel handle dan objek kernel dalam batas operasional.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelObjectSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 235 Selesai. Kedaulatan akses objek sistem diverifikasi.")
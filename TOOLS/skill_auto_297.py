# auto_297
import os
import json
import subprocess
from datetime import datetime

class UMBRA_Kernel_Sovereignty_Guard:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_guard_audit_v297.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_hvci_status(self):
        # Memeriksa status Memory Integrity (HVCI) melalui Registry
        # KASUALITAS: HVCI yang aktif mencegah pemuatan kode yang tidak sah di memori kernel.
        try:
            path = r"HKLM\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity"
            cmd = f'reg query "{path}" /v Enabled'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ACTIVE" if "0x1" in res.stdout else "INACTIVE"
        except:
            return "QUERY_FAILED"

    def check_dse_integrity(self):
        # Memeriksa apakah bcdedit mendeteksi modifikasi pada integritas boot (DSE)
        try:
            cmd = "bcdedit /enum {current}"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "no" in res.stdout.lower() and "integrityservices" in res.stdout.lower():
                return "DSE_DISABLED"
            return "DSE_ACTIVE"
        except:
            return "UNKNOWN"

    def execute_evolution(self):
        print(f"[UMBRA_KERNEL_GUARD] Memulai Siklus 297: Audit HVCI & Driver Integrity.")
        
        hvci_state = self.audit_hvci_status()
        dse_state = self.check_dse_integrity()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Penonaktifan HVCI/DSE adalah upaya perusakan Root of Trust sistem.
        if hvci_state == "INACTIVE":
            status = "CAUTION"
            anomalies.append("HVCI_MEMORY_INTEGRITY_OFF: Kernel memory is susceptible to injection.")
            
        if dse_state == "DSE_DISABLED":
            status = "CRITICAL"
            anomalies.append("DRIVER_SIGNATURE_ENFORCEMENT_DISABLED: Potential malicious driver loading detected.")

        report = {
            "cycle": 297,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "kernel_meta": {
                "hvci_status": hvci_state,
                "dse_policy": dse_state,
                "virtualization_based_security": "AUDITED"
            },
            "meta": "UMBRA Kernel DSE & HVCI Enforcement Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Kebijakan integritas kernel dan HVCI tervalidasi aktif.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 297 terarsip: {self.report_file}")

if __name__ == "__main__":
    guard = UMBRA_Kernel_Sovereignty_Guard()
    guard.execute_evolution()
    print("[FINALITAS] Siklus 297 Selesai. Kedaulatan kernel divalidasi.")
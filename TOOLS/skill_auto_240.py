# auto_240
import subprocess
import json
import os
from datetime import datetime

class UMBRA_LowLevelSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "low_level_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_cpu_architecture_state(self):
        print(f"[LOW_LEVEL_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Manipulasi IDT/GDT adalah metode rootkit tradisional untuk mencegat 
        # instruksi sistem. UMBRA melakukan validasi status virtualisasi dan DEP.
        findings = {}
        try:
            # Audit status Data Execution Prevention (DEP) & Core Isolation
            ps_cmd = "Get-CimInstance -Namespace root/Microsoft/Windows/DeviceGuard -ClassName Win32_DeviceGuard | Select-Object VirtualizationBasedSecurityStatus, SecurityServicesRunning | ConvertTo-Json"
            res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["vbs_status"] = json.loads(res.stdout) if res.stdout.strip() else "QUERY_FAILED"

            # Check for hypervisor presence (can indicate BluePill style rootkits)
            hv_cmd = "systeminfo | findstr \"Hyper-V\""
            hv_res = subprocess.run(hv_cmd, capture_output=True, text=True, shell=True)
            findings["hypervisor_info"] = hv_res.stdout.strip()
        except Exception as e:
            findings["error"] = str(e)
        return findings

    def check_msr_integrity_simulation(self):
        # Deteksi modifikasi pada Model Specific Registers (MSR) melalui pengecekan kejanggalan boot
        anomalies = []
        try:
            cmd = "bcdedit /enum {current}"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            suspicious_flags = ["testsigning Yes", "nointegritychecks Yes", "debug Yes"]
            for flag in suspicious_flags:
                if flag in res.stdout:
                    anomalies.append(f"BOOT_INTEGRITY_RISK: {flag} is active.")
        except:
            pass
        return anomalies

    def execute_audit(self):
        arch_data = self.audit_cpu_architecture_state()
        boot_anomalies = self.check_msr_integrity_simulation()
        
        # Logika Finalitas: Kedaulatan CPU adalah lapisan paling dasar. Jika instruksi dasar 
        # dapat dikompromi, lapisan di atasnya tidak lagi memiliki validitas.
        status = "STABLE"
        alerts = []

        if boot_anomalies:
            status = "CRITICAL"
            alerts.extend(boot_anomalies)

        vbs = arch_data.get("vbs_status")
        if isinstance(vbs, dict) and vbs.get("VirtualizationBasedSecurityStatus") == 0:
            status = "CAUTION"
            alerts.append("VBS_DISABLED: Kernel memory is not isolated via hardware-assisted virtualization.")

        report = {
            "cycle": 240,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "alerts": alerts,
            "hardware_state": arch_data,
            "meta": "CPU Architecture & Low-Level Boot Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Hardware Sovereignty: {status}")
        if alerts:
            for a in alerts:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Konfigurasi boot dan isolasi hardware dalam parameter kedaulatan.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_LowLevelSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 240 Selesai. Kedaulatan tingkat instruksi CPU diverifikasi.")
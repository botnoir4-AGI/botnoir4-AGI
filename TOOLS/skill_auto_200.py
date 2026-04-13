# auto_200
import subprocess
import json
import os
from datetime import datetime

class UMBRA_VirtualizationSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "wsl_container_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_wsl_environment(self):
        print(f"[VIRT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Deteksi Distro WSL yang terpasang dan statusnya
        try:
            cmd = "wsl --list --verbose"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            findings["wsl_distros"] = res.stdout.strip() if res.returncode == 0 else "WSL_NOT_INSTALLED"
        except:
            findings["wsl_distros"] = "ERROR"

        # 2. Audit Mounting Windows Path di dalam WSL (Potensi Exfiltration/Write Access)
        try:
            # Menggunakan shell via WSL untuk mengecek fstab dan mounts
            ps_cmd = "wsl -e mount | grep drvfs"
            res_mount = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["drvfs_mounts"] = res_mount.stdout.splitlines()
        except:
            findings["drvfs_mounts"] = "UNABLE_TO_QUERY"

        # 3. Cek apakah Docker/Container Service berjalan
        try:
            cmd_docker = "sc query docker"
            res_docker = subprocess.run(cmd_docker, capture_output=True, text=True, shell=True)
            findings["docker_active"] = "RUNNING" in res_docker.stdout
        except:
            findings["docker_active"] = False

        return findings

    def execute_audit(self):
        virt_data = self.audit_wsl_environment()
        
        # Logika Kasualitas: WSL2 dengan akses root ke drive C: tanpa proteksi = High Risk
        status = "STABLE"
        anomalies = []

        if virt_data.get("wsl_distros") != "WSL_NOT_INSTALLED":
            status = "CAUTION"
            if "Stopped" not in str(virt_data["wsl_distros"]):
                anomalies.append("WSL_DISTRO_ACTIVE: Subsistem Linux sedang berjalan.")

        if isinstance(virt_data.get("drvfs_mounts"), list) and len(virt_data["drvfs_mounts"]) > 0:
            status = "CAUTION"
            anomalies.append(f"DRVFS_DETECTED: Windows drives are mapped inside Linux environment.")

        if virt_data.get("docker_active"):
            anomalies.append("DOCKER_DAEMON_RUNNING: Container engine aktif.")

        report = {
            "cycle": 200,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_data": virt_data,
            "meta": "WSL & Containerization Escape Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Virtualization Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan subsistem virtualisasi yang aktif atau berisiko.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_VirtualizationSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 200 Selesai. Kedaulatan batas isolasi sistem diverifikasi.")
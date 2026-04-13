# auto_197
import subprocess
import json
import os
import winreg
from datetime import datetime

class UMBRA_RegistrySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "reg_hijack_audit_v1.json")
        self.com_targets = [
            r"CLSID\{0002DF01-0000-0000-C000-000000000046}\InprocServer32", # Internet Explorer
            r"CLSID\{083863F1-70DE-11d0-BD40-00A0C911CE86}\InprocServer32", # DirectShow
            r"CLSID\{7C85E770-B2AD-11D0-99B4-00C04FC2995D}\InprocServer32"  # Task Scheduler
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_com_hijacking(self):
        print(f"[REG_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        for target in self.com_targets:
            try:
                # Check User-level override (HKCU) which takes precedence over HKLM
                key_path = f"Software\\Classes\\{target}"
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                    value, _ = winreg.QueryValueEx(key, "")
                    findings.append({
                        "type": "COM_HIJACK_POTENTIAL",
                        "clsid": target,
                        "path": value,
                        "scope": "HKCU_OVERRIDE"
                    })
            except WindowsError:
                continue
        return findings

    def check_image_file_execution_options(self):
        ifeo_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options"
        suspicious_ifeo = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, ifeo_path) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    sub_name = winreg.EnumKey(key, i)
                    with winreg.OpenKey(key, sub_name) as subkey:
                        try:
                            debugger, _ = winreg.QueryValueEx(subkey, "Debugger")
                            suspicious_ifeo.append({"process": sub_name, "debugger": debugger})
                        except WindowsError:
                            continue
        except WindowsError:
            pass
        return suspicious_ifeo

    def execute_audit(self):
        com_data = self.scan_com_hijacking()
        ifeo_data = self.check_image_file_execution_options()
        
        # Logika Finalitas: HKCU COM Hijacking adalah teknik umum malware 'fileless'
        status = "STABLE"
        anomalies = []

        if com_data:
            status = "CRITICAL"
            for c in com_data:
                anomalies.append(f"COM_OVERRIDE: {c['clsid']} -> {c['path']}")

        if ifeo_data:
            status = "CRITICAL"
            for i in ifeo_data:
                anomalies.append(f"IFEO_DEBUGGER: {i['process']} ditumpangi oleh {i['debugger']}")

        report = {
            "cycle": 197,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw": {"com_hijacks": com_data, "ifeo": ifeo_data},
            "meta": "Registry Logic Hijacking & COM Redirection Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Registry Logic Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Tidak ditemukan pembajakan objek COM atau Image File Execution.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_RegistrySentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 197 Selesai. Integritas logika Registry diverifikasi.")
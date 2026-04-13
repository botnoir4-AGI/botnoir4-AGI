# auto_163
import winreg
import json
import os
from datetime import datetime

class NetshSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "netsh_audit_results.json")
        self.reg_path = r"SOFTWARE\Microsoft\NetSh"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_helpers(self):
        print(f"[NETSH_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Daftar Helper DLL standar Windows (Whitelist)
        trusted_helpers = ["ifmon.dll", "ipmontr.dll", "ippromon.dll", "netiohlp.dll", 
                           "dgnet.dll", "rasmontr.dll", "fwcfg.dll", "hnetcfg.dll"]
        
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as key:
                i = 0
                while True:
                    try:
                        # EnumValue returns (name, value, type)
                        name, value, reg_type = winreg.EnumValue(key, i)
                        dll_name = str(value).lower()
                        
                        # Deteksi DLL di luar whitelist atau di folder tidak standar
                        if not any(trusted in dll_name for trusted in trusted_helpers):
                            findings.append({
                                "helper_name": name,
                                "dll_path": value,
                                "risk": "UNRECOGNIZED_NETSH_HELPER"
                            })
                        i += 1
                    except OSError:
                        break
        except FileNotFoundError:
            print("[!] NetSh Registry key not found.")
        except Exception as e:
            print(f"[!] Registry Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.audit_helpers()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Network Shell Helper DLL Persistence Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Shell Infrastructure: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Unrecognized Netsh Helper: {a['helper_name']} -> {a['dll_path']}")
        else:
            print("[SAFE] Tidak ditemukan Netsh Helper DLL yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = NetshSentinel()
    sentinel.execute_audit()
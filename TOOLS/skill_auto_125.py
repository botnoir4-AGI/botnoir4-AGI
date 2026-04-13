# auto_125
import subprocess
import json
import os
import re
from datetime import datetime

class WFPAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "wfp_network_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_wfp_state(self):
        print(f"[WFP_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan netsh untuk dump konfigurasi WFP
        xml_path = os.path.join(self.output_dir, "wfp_state.xml")
        try:
            subprocess.run(f"netsh wfp show state file=\"{xml_path}\"", capture_output=True, shell=True, timeout=30)
            if os.path.exists(xml_path):
                with open(xml_path, 'r', encoding='utf-16') as f:
                    return f.read()
            return ""
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_wfp(self, raw_xml):
        anomalies = []
        # Mencari filter yang melakukan 'CALLOUT' (Intersepsi Kernel)
        # Sering digunakan untuk injeksi konten atau pencurian data tersamar
        callout_matches = re.findall(r"<displayData>\s+<name>(.*?)</name>.*?<actionType>CALLOUT</actionType>", raw_xml, re.DOTALL)
        
        # Daftar provider tepercaya (Microsoft, Windows Firewall)
        trusted_providers = ["Microsoft", "Windows Filtering Platform", "Windows Firewall"]
        
        for name in callout_matches:
            is_trusted = any(tp in name for tp in trusted_providers)
            if not is_trusted:
                anomalies.append({
                    "filter_name": name,
                    "action": "CALLOUT",
                    "risk": "KERNEL_LEVEL_NETWORK_INTERCEPTION"
                })
        return anomalies

    def execute_audit(self):
        raw_data = self.get_wfp_state()
        threats = self.analyze_wfp(raw_data)
        
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "summary": "Audit Windows Filtering Platform Callout Integrity"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Stack Integrity (WFP): {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Interseptor Jaringan Terdeteksi: {t['filter_name']}")
        else:
            print("[SAFE] Tidak ditemukan filter callout jaringan pihak ketiga yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log disimpan di: {self.log_file}")

if __name__ == "__main__":
    sentinel = WFPAuditor()
    sentinel.execute_audit()